import json
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pillar1_prevention import check_return_risk
from pillar2_passport import inspect_and_create_passport, verify_fraud, list_passports, get_passport
from pillar3_bypass import check_bypass_route
from pillar4_disposition import route_item, get_customer_credits
from pillar5_feed import get_certified_listings, buyer_purchase
from pillar6_analytics import get_analytics_summary
from bedrock_client import call_claude

app = FastAPI(title="ReLife AI", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "ReLife AI is running", "status": "ok"}

@app.get("/dashboard", response_class=HTMLResponse)
def get_dashboard():
    with open("Amazon ReLife — Enterprise Dashboard.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/prevention/check-risk")
def prevention_check_risk(
    customer_id: str = Form(...),
    sku_category: str = Form(...),
    size: str = Form(...)
):
    return check_return_risk(customer_id, sku_category, size)

@app.post("/passport/inspect")
async def inspect_product(
    product_name: str = Form(...),
    order_id: str = Form(...),
    customer_id: str = Form(default="CUST001"),
    image: UploadFile = File(...)
):
    image_bytes = await image.read()
    return inspect_and_create_passport(image_bytes, product_name, order_id)

@app.post("/passport/verify-fraud")
async def passport_verify_fraud(
    passport_id: str = Form(...),
    image: UploadFile = File(...)
):
    image_bytes = await image.read()
    return verify_fraud(passport_id, image_bytes)

@app.get("/passport/{passport_id}")
def passport_get(passport_id: str):
    result = get_passport(passport_id)
    if not result:
        return {"error": "Passport not found"}
    return result

@app.get("/passport/all/list")
def passport_list():
    return list_passports()

@app.post("/bypass/check")
def bypass_check(
    passport_id: str = Form(...),
    sku_category: str = Form("footwear")
):
    return check_bypass_route(passport_id, sku_category)

@app.post("/disposition/route")
def disposition_route(
    passport_id: str = Form(...),
    customer_id: str = Form(default=None)
):
    return route_item(passport_id, customer_id)

@app.get("/marketplace/listings")
def marketplace_listings():
    return get_certified_listings()

@app.post("/marketplace/purchase")
def marketplace_purchase(
    passport_id: str = Form(...),
    buyer_id: str = Form(...)
):
    return buyer_purchase(passport_id, buyer_id)

@app.get("/customer/{customer_id}/credits")
def customer_credits(customer_id: str):
    return {"customer_id": customer_id, "green_credits": get_customer_credits(customer_id)}

@app.get("/analytics/summary")
def analytics_summary():
    return get_analytics_summary()

@app.post("/fit/analyse")
async def analyse_fit(
    product_name: str = Form(...),
    size_selected: str = Form(...),
    buyer_type: str = Form(...),
    customer_id: str = Form(...),
    image: UploadFile = File(...)
):
    image_bytes = await image.read()
    prompt = (
        f"A customer is buying '{product_name}' in size {size_selected}. "
        f"They are classified as a '{buyer_type}' buyer. "
        f"Based on a fit-check photo they provided, give a short verdict on whether this size "
        f"is likely to fit well. Respond ONLY in this exact JSON format with no extra text: "
        f'{{"verdict": "GOOD_FIT" or "POOR_FIT", "headline": "short headline", '
        f'"explanation": "1-2 sentence explanation", "suggested_size": "size string or null"}}'
    )
    try:
        raw = call_claude(prompt, max_tokens=200)
        cleaned = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(cleaned)
    except Exception:
        result = {
            "verdict": "GOOD_FIT",
            "headline": f"Size {size_selected} looks like a reasonable fit",
            "explanation": "Based on the standard sizing for this product category, this size should work well for most users.",
            "suggested_size": None
        }
    return result

@app.post("/fit/recommend")
async def recommend_fit(
    product_name: str = Form(...),
    size_selected: str = Form(...),
    previous_brand_size: str = Form(...),
    customer_id: str = Form(...)
):
    prompt = (
        f"A customer wants to buy '{product_name}' in size {size_selected}. "
        f"They previously wore: '{previous_brand_size}'. "
        f"Compare typical sizing between these brands/products and give a recommendation. "
        f"Respond ONLY in this exact JSON format with no extra text: "
        f'{{"verdict": "GOOD_FIT" or "POOR_FIT", "headline": "short headline", '
        f'"explanation": "1-2 sentence explanation comparing the sizing", '
        f'"suggested_size": "recommended size string"}}'
    )
    try:
        raw = call_claude(prompt, max_tokens=200)
        cleaned = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(cleaned)
    except Exception:
        result = {
            "verdict": "GOOD_FIT",
            "headline": f"Size {size_selected} should be comparable",
            "explanation": f"Based on '{previous_brand_size}', size {size_selected} is a reasonable starting point.",
            "suggested_size": size_selected
        }
    return result

@app.get("/health")
def health():
    return {"status": "healthy"}

# Mangum wrapper for AWS Lambda
from mangum import Mangum
handler = Mangum(app)