from dynamo_client import list_passports as db_list_passports, convert_decimals
from dynamo_client import credits_table


def get_analytics_summary() -> dict:
    # --- Scan all passports ---
    all_passports = db_list_passports()

    total_co2 = 0.0
    total_revenue = 0.0
    fraud_blocks = 0
    items_sold = 0

    for p in all_passports:
        total_co2 += float(p.get("carbon_saved_kg", 0))

        if p.get("fraud_flag"):
            fraud_blocks += 1

        if p.get("sold"):
            items_sold += 1
            grade = p.get("grade", "B")
            base_price = 8500
            discount = 0.30 if grade == "A" else 0.45
            total_revenue += base_price * (1 - discount)

    # --- Recent passports (6 most recent by created_at) ---
    sorted_passports = sorted(
        all_passports,
        key=lambda x: x.get("created_at", ""),
        reverse=True
    )
    recent = []
    for p in sorted_passports[:6]:
        recent.append({
            "passport_id": p.get("passport_id"),
            "product_name": p.get("product_name"),
            "grade": p.get("grade"),
            "health_score": p.get("health_score"),
            "created_at": p.get("created_at"),
            "sold": p.get("sold", False),
        })

    # --- Scan credits table ---
    credits_response = credits_table.scan()
    credits_items = credits_response.get("Items", [])
    credits_items = [convert_decimals(item) for item in credits_items]

    total_active_credits = 0
    customers = []
    for item in credits_items:
        gc = int(item.get("green_credits", 0))
        total_active_credits += gc
        customers.append({
            "customer_id": item.get("customer_id"),
            "green_credits": gc
        })

    return {
        "total_co2_saved_kg": round(total_co2, 2),
        "total_items_processed": len(all_passports),
        "total_revenue_recovered": int(total_revenue),
        "total_active_credits": total_active_credits,
        "fraud_blocks": fraud_blocks,
        "items_sold": items_sold,
        "customers": customers,
        "recent_passports": recent
    }
