import uuid
import json
import random
import os
from datetime import datetime
from PIL import Image
import imagehash
from io import BytesIO
import boto3
from bedrock_client import call_claude
from dynamo_client import put_passport as db_put_passport, get_passport as db_get_passport, list_passports as db_list_passports
from rekognition_client import detect_labels

s3_client = boto3.client('s3', region_name=os.getenv('AWS_REGION', 'us-east-1'))
MEDIA_BUCKET = os.getenv('MEDIA_BUCKET', 'relife-media-bucket-local')

GRADE_A_MIN = 90
GRADE_B_MIN = 70
GRADE_C_MIN = 50


def grade_from_score(score: int) -> str:
    if score >= GRADE_A_MIN:
        return "A"
    if score >= GRADE_B_MIN:
        return "B"
    if score >= GRADE_C_MIN:
        return "C"
    return "D"


def calculate_carbon_saved(grade: str) -> float:
    savings = {"A": 5.2, "B": 3.8, "C": 2.1, "D": 0.5}
    return savings.get(grade, 0)


def inspect_and_create_passport(image_bytes, product_name: str, order_id: str) -> dict:
    img = Image.open(BytesIO(image_bytes))
    phash = str(imagehash.phash(img))

    passport_id = f"RP-{str(uuid.uuid4())[:8].upper()}"

    try:
        s3_client.put_object(
            Bucket=MEDIA_BUCKET,
            Key=f"{passport_id}.jpg",
            Body=image_bytes,
            ContentType='image/jpeg'
        )
    except Exception as e:
        print(f"Failed to upload to S3: {e}")

    try:
        labels = detect_labels(image_bytes)
        detected_features = [label['Name'] for label in labels]
    except Exception:
        detected_features = []

    health_score = int(random.randint(72, 97))
    grade = grade_from_score(health_score)
    trust_score = int(min(99, health_score + 5))
    carbon_saved = float(calculate_carbon_saved(grade))

    prompt = f"""A returned product called "{product_name}" has a condition health score of {health_score}/100, grade {grade}.
Rekognition detected: {', '.join(detected_features)}.
Reply with ONLY valid JSON, no extra text, in this exact format:
{{"condition_summary": "one short sentence describing likely condition", "defects": ["list", "of", "possible", "defects"], "accessories_present": true}}"""

    try:
        raw = call_claude(prompt, max_tokens=150)
        cleaned = raw.strip().strip("```json").strip("```").strip()
        result = json.loads(cleaned)
    except Exception:
        result = {
            "condition_summary": f"Item shows {grade}-grade wear consistent with health score {health_score}.",
            "defects": [] if health_score > 85 else ["minor scratches", "light wear"],
            "accessories_present": True
        }

    passport = {
        "passport_id": passport_id,
        "order_id": order_id,
        "product_name": product_name,
        "health_score": health_score,
        "grade": grade,
        "trust_score": trust_score,
        "carbon_saved_kg": carbon_saved,
        "condition_summary": result.get("condition_summary", ""),
        "defects_detected": result.get("defects", []),
        "accessories_present": result.get("accessories_present", True),
        "image_hash": phash,
        "lifecycle_status": "PENDING_DISPOSITION",
        "created_at": datetime.utcnow().isoformat(),
        "fraud_flag": False,
        "sold": False,
        "buyer_id": None
    }

    db_put_passport(passport)
    return passport


def verify_fraud(passport_id: str, current_image_bytes) -> dict:
    passport = get_passport(passport_id)
    if not passport:
        return {"fraud_detected": True, "reason": "Passport not found"}

    img = Image.open(BytesIO(current_image_bytes))
    current_hash = str(imagehash.phash(img))
    original_hash = imagehash.hex_to_hash(passport["image_hash"])
    new_hash = imagehash.hex_to_hash(current_hash)
    distance = original_hash - new_hash

    if distance > 15:
        return {
            "fraud_detected": True,
            "fraud_risk": "HIGH",
            "message": "Item does not visually match the original passport. Return flagged for review.",
            "hash_distance": distance
        }

    return {
        "fraud_detected": False,
        "fraud_risk": "LOW",
        "message": "Item matches passport. Custody transfer approved.",
        "hash_distance": distance
    }


def get_passport(passport_id: str):
    return db_get_passport(passport_id)


def list_passports():
    return db_list_passports()