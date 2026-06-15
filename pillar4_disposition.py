from pillar2_passport import get_passport
from dynamo_client import update_passport_status as db_update_status, add_credits as db_add_credits, get_credits as db_get_credits

DISPOSITION_MAP = {
    "A": {
        "action": "RESELL",
        "route": "ReLife Certified Marketplace",
        "description": "Item certified for direct resale to nearby buyer.",
        "color": "#1A6E3C"
    },
    "B": {
        "action": "REFURBISH",
        "route": "Amazon Renewed Partner Network",
        "description": "Routed to refurbishment partner. Work order auto-generated.",
        "color": "#1558A8"
    },
    "C": {
        "action": "DONATE",
        "route": "NGO Charity Network / Exchange Program",
        "description": "Routed to charity partner or facilitated as a direct exchange.",
        "color": "#8B6914"
    },
    "D": {
        "action": "RECYCLE",
        "route": "Parts Recovery & Recycling",
        "description": "Component extraction initiated. Tax receipt auto-generated.",
        "color": "#B5451B"
    }
}

SELLER_CREDITS = 100


def route_item(passport_id: str, seller_customer_id: str = None) -> dict:
    passport = get_passport(passport_id)
    if not passport:
        return {"error": "Passport not found"}

    grade = passport["grade"]
    disposition = DISPOSITION_MAP[grade].copy()

    db_update_status(passport_id, disposition["action"])

    credits_issued = 0
    total_credits = 0
    if seller_customer_id:
        total_credits = db_add_credits(seller_customer_id, SELLER_CREDITS)
        credits_issued = SELLER_CREDITS

    return {
        "passport_id": passport_id,
        "product_name": passport["product_name"],
        "grade": grade,
        "health_score": passport["health_score"],
        "disposition": disposition,
        "green_credits_issued": credits_issued,
        "total_credits_for_seller": total_credits,
        "carbon_saved_kg": passport["carbon_saved_kg"]
    }


def get_customer_credits(customer_id: str) -> int:
    return db_get_credits(customer_id)