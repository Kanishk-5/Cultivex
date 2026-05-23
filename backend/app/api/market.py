"""
Market prices API routes - public endpoint (no auth required).
"""
from fastapi import APIRouter, Query
from app.services.market_service import get_market_prices, get_price_trend, get_all_crops_prices

router = APIRouter()

VALID_CROPS = [
    "rice", "maize", "chickpea", "kidneybeans", "pigeonpeas",
    "mothbeans", "mungbean", "blackgram", "lentil", "pomegranate",
    "banana", "mango", "grapes", "watermelon", "muskmelon",
    "apple", "orange", "papaya", "coconut", "cotton", "jute", "coffee"
]


@router.get("")
async def market_overview(lang: str = "en"):
    """Get current market prices for all 22 crops."""
    # We update get_all_crops_prices to accept lang if needed, 
    # but for simplicity we'll just map over it here or update the service.
    from app.services.market_service import BASE_PRICES
    return [
        get_market_prices(crop, use_live=False, lang=lang)
        for crop in BASE_PRICES.keys()
    ]


@router.get("/crop/{crop_name}")
async def crop_price(
    crop_name: str,
    region: str = Query("All", description="Region filter"),
    lang: str = "en",
):
    """Get current market price for a specific crop."""
    if crop_name.lower() not in VALID_CROPS:
        return {"error": f"Crop '{crop_name}' not found", "valid_crops": VALID_CROPS}
    return get_market_prices(crop_name.lower(), region, lang=lang)


@router.get("/trend/{crop_name}")
async def price_trend(
    crop_name: str,
    days: int = Query(30, ge=7, le=90, description="Number of days of history"),
):
    """Get price trend data for charts (last N days)."""
    if crop_name.lower() not in VALID_CROPS:
        return {"error": f"Crop '{crop_name}' not found", "valid_crops": VALID_CROPS}
    return {"crop": crop_name, "trend": get_price_trend(crop_name.lower(), days)}
