import json
from bedrock_client import call_claude

HIGH_RISK_THRESHOLD = 0.60

CUSTOMER_HISTORY = {
    "CUST001": {
        "name": "Rahul Sharma",
        "return_history": [
            {"sku": "SHOE-NK-001", "size": "8", "reason": "too small", "category": "footwear"},
            {"sku": "SHOE-AD-002", "size": "8", "reason": "size mismatch", "category": "footwear"}
        ]
    },
    "CUST002": {
        "name": "Priya Mehta",
        "return_history": []
    }
}

def check_return_risk(customer_id: str, sku_category: str, size_selected: str) -> dict:
    customer = CUSTOMER_HISTORY.get(customer_id, {"name": "New Customer", "return_history": []})

    relevant_returns = [
        r for r in customer["return_history"]
        if r["category"] == sku_category and r["size"] == size_selected
    ]

    if not relevant_returns:
        return {
            "customer_name": customer["name"],
            "risk_level": "LOW",
            "risk_score": 0.1,
            "show_warning": False,
            "message": "No conflicting return history found.",
            "recommended_size": size_selected
        }

    prompt = f"""A customer has returned {len(relevant_returns)} items in the {sku_category} category at size {size_selected}.
Reasons given: {[r['reason'] for r in relevant_returns]}.

Reply with ONLY valid JSON, no extra text, in this exact format:
{{"risk_score": 0.75, "recommended_size": "9", "reason": "short one sentence explanation"}}"""

    try:
        raw = call_claude(prompt, max_tokens=150)
        cleaned = raw.strip().strip("```json").strip("```").strip()
        result = json.loads(cleaned)
    except Exception:
        result = {
            "risk_score": 0.75,
            "recommended_size": str(int(size_selected) + 1) if size_selected.isdigit() else size_selected,
            "reason": "This size has caused fit issues for you before."
        }

    risk_score = float(result.get("risk_score", 0.5))

    return {
        "customer_name": customer["name"],
        "risk_level": "HIGH" if risk_score > HIGH_RISK_THRESHOLD else "MEDIUM",
        "risk_score": risk_score,
        "show_warning": risk_score > HIGH_RISK_THRESHOLD,
        "recommended_size": result.get("recommended_size", size_selected),
        "message": result.get("reason", "This size may not fit well based on your history."),
        "previous_returns": len(relevant_returns)
    }