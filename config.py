import os

AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID", "dummy_key")
AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY", "dummy_secret")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

BEDROCK_MODEL_ID = "us.anthropic.claude-haiku-4-5-20251001-v1:0"

TABLE_PASSPORTS = "ReLifePassports"
TABLE_CUSTOMERS = "ReLifeCustomers"
TABLE_CREDITS = "ReLifeCredits"

SQS_QUEUE_NAME = "relife-risk-queue"

FRAUD_THRESHOLD = 0.92
HIGH_RISK_THRESHOLD = 0.60
GRADE_A_MIN = 90
GRADE_B_MIN = 70
GRADE_C_MIN = 50

SELLER_CREDITS = 100
BUYER_CREDITS = 75

DISPOSITION_MAP = {
    "A": {
        "action": "RESELL",
        "route": "ReLife Certified Marketplace",
        "description": "Item certified for direct resale",
        "color": "#1A6E3C"
    },
    "B": {
        "action": "REFURBISH",
        "route": "Amazon Renewed Partner Network",
        "description": "Routed to refurbishment partner",
        "color": "#1558A8"
    },
    "C": {
        "action": "DONATE",
        "route": "NGO Charity Network",
        "description": "Routed to charity partner",
        "color": "#8B6914"
    },
    "D": {
        "action": "RECYCLE",
        "route": "Parts Recovery",
        "description": "Component extraction initiated",
        "color": "#B5451B"
    }
}

AMAZON_DARK = "#232F3E"
AMAZON_ORANGE = "#FF9900"
AMAZON_LIGHT = "#FEBD69"