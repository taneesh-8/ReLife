import boto3
from decimal import Decimal
from botocore.exceptions import ClientError
from config import AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION, TABLE_PASSPORTS, TABLE_CUSTOMERS, TABLE_CREDITS

dynamodb = boto3.resource(
    "dynamodb",
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)

passports_table = dynamodb.Table(TABLE_PASSPORTS)
credits_table = dynamodb.Table(TABLE_CREDITS)


def convert_floats(obj):
    if isinstance(obj, float):
        return Decimal(str(obj))
    if isinstance(obj, dict):
        return {k: convert_floats(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [convert_floats(v) for v in obj]
    return obj


def convert_decimals(obj):
    if isinstance(obj, Decimal):
        if obj % 1 == 0:
            return int(obj)
        return float(obj)
    if isinstance(obj, dict):
        return {k: convert_decimals(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [convert_decimals(v) for v in obj]
    return obj


def put_passport(passport: dict):
    item = convert_floats(passport)
    passports_table.put_item(Item=item)


def get_passport(passport_id: str):
    response = passports_table.get_item(Key={"passport_id": passport_id})
    item = response.get("Item")
    return convert_decimals(item) if item else None


def list_passports():
    response = passports_table.scan()
    items = response.get("Items", [])
    return [convert_decimals(item) for item in items]


def update_passport_status(passport_id: str, status: str):
    passports_table.update_item(
        Key={"passport_id": passport_id},
        UpdateExpression="SET lifecycle_status = :s",
        ExpressionAttributeValues={":s": status}
    )


def claim_passport_for_purchase(passport_id: str, buyer_id: str) -> bool:
    """
    Atomically marks a passport as sold to buyer_id.
    Returns True if this call won the purchase.
    Returns False if the item was already sold (race lost) or doesn't exist.
    """
    try:
        passports_table.update_item(
            Key={"passport_id": passport_id},
            UpdateExpression="SET sold = :true, buyer_id = :buyer, lifecycle_status = :status",
            ConditionExpression="attribute_exists(passport_id) AND (attribute_not_exists(sold) OR sold = :false)",
            ExpressionAttributeValues={
                ":true": True,
                ":false": False,
                ":buyer": buyer_id,
                ":status": "SOLD"
            }
        )
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return False
        raise


def add_credits(customer_id: str, amount: int) -> int:
    response = credits_table.update_item(
        Key={"customer_id": customer_id},
        UpdateExpression="SET green_credits = if_not_exists(green_credits, :zero) + :amt",
        ExpressionAttributeValues={":zero": 0, ":amt": amount},
        ReturnValues="UPDATED_NEW"
    )
    return int(response["Attributes"]["green_credits"])


def get_credits(customer_id: str) -> int:
    response = credits_table.get_item(Key={"customer_id": customer_id})
    item = response.get("Item")
    return int(item["green_credits"]) if item else 0