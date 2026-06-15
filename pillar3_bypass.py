import random
from pillar2_passport import get_passport

NEARBY_DEMAND = [
    {"buyer_id": "BUYER001", "buyer_name": "Ananya Rao", "sku_category": "footwear", "distance_km": 2.4, "location": "Sector 12, Bangalore"},
    {"buyer_id": "BUYER002", "buyer_name": "Vikram Singh", "sku_category": "electronics", "distance_km": 4.1, "location": "Civil Lines, Khurja"},
    {"buyer_id": "BUYER003", "buyer_name": "Sneha Gupta", "sku_category": "footwear", "distance_km": 6.8, "location": "Railway Road, Khurja"},
]

BYPASS_RADIUS_KM = 5.0


def check_bypass_route(passport_id: str, sku_category: str = "footwear") -> dict:
    passport = get_passport(passport_id)
    if not passport:
        return {"error": "Passport not found"}

    grade = passport["grade"]

    if grade not in ("A", "B"):
        return {
            "bypass_available": False,
            "reason": f"Grade {grade} items are not eligible for direct bypass routing.",
            "passport_id": passport_id
        }

    matches = [
        d for d in NEARBY_DEMAND
        if d["sku_category"] == sku_category and d["distance_km"] <= BYPASS_RADIUS_KM
    ]

    if not matches:
        return {
            "bypass_available": False,
            "reason": "No nearby demand match found within bypass radius. Routing to warehouse normally.",
            "passport_id": passport_id
        }

    match = min(matches, key=lambda d: d["distance_km"])
    co2_saved = round(random.uniform(1.8, 3.5), 2)

    return {
        "bypass_available": True,
        "passport_id": passport_id,
        "product_name": passport["product_name"],
        "grade": grade,
        "matched_buyer": match["buyer_name"],
        "buyer_location": match["location"],
        "distance_km": match["distance_km"],
        "co2_saved_kg": co2_saved,
        "message": f"Certified item matched with {match['buyer_name']} ({match['distance_km']}km away). Warehouse bypassed — Flex driver rerouted directly to buyer."
    }