from pillar2_passport import list_passports
from dynamo_client import add_credits as db_add_credits, get_credits as db_get_credits, claim_passport_for_purchase

BUYER_CREDITS = 75


def get_certified_listings(category_filter: str = None) -> list:
    all_passports = list_passports()
    certified = [
        p for p in all_passports
        if p.get("lifecycle_status") in ["RESELL", "REFURBISH", "PENDING_DISPOSITION"]
        and p.get("grade") in ["A", "B"]
        and not p.get("sold", False)
    ]
    listings = []
    for p in certified:
        original_estimate = 8500
        discount = 0.30 if p["grade"] == "A" else 0.45
        resale_price = int(original_estimate * (1 - discount))
        listings.append({
            "passport_id": p["passport_id"],
            "product_name": p["product_name"],
            "grade": p["grade"],
            "health_score": p["health_score"],
            "trust_score": p["trust_score"],
            "carbon_saved_kg": p["carbon_saved_kg"],
            "resale_price": resale_price,
            "badge": "ReLife Certified" if p["grade"] == "A" else "ReLife Verified"
        })
    return sorted(listings, key=lambda x: x["health_score"], reverse=True)


def buyer_purchase(passport_id: str, buyer_customer_id: str) -> dict:
    won = claim_passport_for_purchase(passport_id, buyer_customer_id)

    if not won:
        return {
            "status": "UNAVAILABLE",
            "passport_id": passport_id,
            "message": "Sorry, this item was just purchased by another buyer. Please refresh the listings."
        }

    total_credits = db_add_credits(buyer_customer_id, BUYER_CREDITS)
    return {
        "status": "PURCHASED",
        "passport_id": passport_id,
        "buyer_id": buyer_customer_id,
        "green_credits_earned": BUYER_CREDITS,
        "total_credits": total_credits,
        "message": f"You chose certified pre-owned. +{BUYER_CREDITS} Green Credits added to your account."
    }