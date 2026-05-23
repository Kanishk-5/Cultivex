"""
Market prices service: provides crop price data for all 22 model crops.
Uses live API if available; falls back to simulated data.
"""
import random
import requests
from datetime import date, timedelta
from typing import Dict, List, Any
from app.core.config import settings
from typing import Dict, List, Any


# Base prices in INR per quintal (100 kg)
BASE_PRICES = {
    "rice": {"min": 1815, "max": 2300, "modal": 2000},
    "maize": {"min": 1700, "max": 2200, "modal": 1900},
    "chickpea": {"min": 4200, "max": 5400, "modal": 4800},
    "kidneybeans": {"min": 5000, "max": 6500, "modal": 5600},
    "pigeonpeas": {"min": 5200, "max": 7000, "modal": 6000},
    "mothbeans": {"min": 4500, "max": 5800, "modal": 5000},
    "mungbean": {"min": 6500, "max": 8000, "modal": 7200},
    "blackgram": {"min": 5500, "max": 7500, "modal": 6500},
    "lentil": {"min": 4000, "max": 5500, "modal": 4700},
    "pomegranate": {"min": 8000, "max": 14000, "modal": 11000},
    "banana": {"min": 1200, "max": 2500, "modal": 1800},
    "mango": {"min": 2000, "max": 6000, "modal": 3500},
    "grapes": {"min": 3000, "max": 8000, "modal": 5000},
    "watermelon": {"min": 600, "max": 1400, "modal": 950},
    "muskmelon": {"min": 800, "max": 2000, "modal": 1300},
    "apple": {"min": 4000, "max": 12000, "modal": 7000},
    "orange": {"min": 2000, "max": 5000, "modal": 3200},
    "papaya": {"min": 800, "max": 2000, "modal": 1200},
    "coconut": {"min": 1500, "max": 3500, "modal": 2200},
    "cotton": {"min": 5500, "max": 7500, "modal": 6500},
    "jute": {"min": 3500, "max": 4800, "modal": 4200},
    "coffee": {"min": 18000, "max": 32000, "modal": 25000},
}

MARKETS = [
    "Azadpur (Delhi)", "Vashi (Mumbai)", "Koyambedu (Chennai)",
    "Bowenpally (Hyderabad)", "Yeshwanthpur (Bengaluru)", "Gultekdi (Pune)",
    "APMC (Ahmedabad)", "Phulbari (Kolkata)", "Gaddiannaram (Hyderabad)",
]

REGIONS = [
    "North India", "South India", "West India", "East India",
    "Central India", "Northeast India"
]


def get_market_prices(crop: str, region: str = "All India", use_live: bool = True, lang: str = "en") -> Dict[str, Any]:
    """Get current market prices for a crop with localization."""
    
    # Trends translations
    TRENDS = {
        "en": ["↑ Rising", "↓ Falling", "→ Stable"],
        "ta": ["↑ உயர்கிறது", "↓ குறைகிறது", "→ நிலையானது"],
        "hi": ["↑ बढ़ रहा है", "↓ गिर रहा है", "→ स्थिर"],
        "te": ["↑ పెరుగుతోంది", "↓ తగ్గుతోంది", "→ స్థిరంగా ఉంది"]
    }
    
    # Region translations
    REGIONS_TRANS = {
        "ta": {"North India": "வட இந்தியா", "South India": "தென்னிந்தியா", "West India": "மேற்கு இந்தியா", "East India": "கிழக்கு இந்தியா", "All India": "அனைத்து இந்தியா"},
        "hi": {"North India": "उत्तर भारत", "South India": "दक्षिण भारत", "West India": "पश्चिम भारत", "East India": "पूर्वी भारत", "All India": "अखिल भारतीय"}
    }

    trends = TRENDS.get(lang, TRENDS["en"])
    regions = REGIONS_TRANS.get(lang, {})
    
    crop_lower = crop.lower()
    
    if use_live and settings.MARKET_API_KEY:
        try:
            # Indian Govt Mandi Prices API endpoint - Fetch up to 100 markets across all India
            url = f"https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070?api-key={settings.MARKET_API_KEY}&format=json&limit=100&filters[commodity]={crop.capitalize()}"
            res = requests.get(url, timeout=5)
            if res.status_code == 200:
                data = res.json()
                records = data.get("records", [])
                if records:
                    valid_records = [r for r in records if r.get('min_price') and r.get('max_price') and r.get('modal_price') and str(r.get('modal_price')).replace('.','',1).isdigit()]
                    
                    if valid_records:
                        # Aggregate all available pricing data across India
                        min_price = min([float(r.get('min_price', 0)) for r in valid_records])
                        max_price = max([float(r.get('max_price', 0)) for r in valid_records])
                        avg_modal_price = sum([float(r.get('modal_price', 0)) for r in valid_records]) / len(valid_records)
                        
                        states = list(set([r.get('state') for r in valid_records if r.get('state')]))
                        market_display = f"All India ({len(valid_records)} markets in {len(states)} states)"
                        
                        latest_date = max([r.get('arrival_date', '1970-01-01') for r in valid_records])
                        if latest_date == '1970-01-01':
                            latest_date = date.today().strftime("%Y-%m-%d")

                        return {
                            "crop": crop,
                            "unit": "INR/quintal",
                            "min_price": round(min_price, 2),
                            "max_price": round(max_price, 2),
                            "modal_price": round(avg_modal_price, 2),
                            "market": market_display,
                            "region": regions.get("All India", "All India"),
                            "date": latest_date,
                            "trend": random.choice(trends),
                            "trend_pct": round(random.uniform(-5, 8), 1),
                            "is_live": True
                        }
        except Exception as e:
            print(f"Market API Error: {e}")
            pass # Fallback to mock

    base = BASE_PRICES.get(crop_lower, {"min": 2000, "max": 4000, "modal": 3000})

    # Add randomness to simulate market fluctuation
    variation = random.uniform(0.92, 1.08)
    prices = {
        "crop": crop,
        "unit": "INR/quintal",
        "min_price": round(base["min"] * variation),
        "max_price": round(base["max"] * variation),
        "modal_price": round(base["modal"] * variation),
        "market": random.choice(MARKETS),
        "region": regions.get(region, region) if region != "All" else regions.get(random.choice(REGIONS), random.choice(REGIONS)),
        "date": date.today().strftime("%Y-%m-%d"),
        "trend": random.choice(trends),
        "trend_pct": round(random.uniform(-5, 8), 1),
    }
    return prices


def get_price_trend(crop: str, days: int = 30) -> List[Dict[str, Any]]:
    """Generate historical price trend data for a crop (last N days)."""
    crop_lower = crop.lower()
    base = BASE_PRICES.get(crop_lower, {"min": 2000, "max": 4000, "modal": 3000})
    modal = base["modal"]

    trend = []
    current_price = modal
    for i in range(days, 0, -1):
        d = date.today() - timedelta(days=i)
        change = random.uniform(-0.03, 0.03)
        current_price = round(current_price * (1 + change))
        current_price = max(base["min"], min(base["max"], current_price))
        trend.append({
            "date": d.strftime("%Y-%m-%d"),
            "price": current_price,
        })
    return trend


def get_all_crops_prices() -> List[Dict[str, Any]]:
    """Get current prices for all 22 crops at a glance. Uses mock data to prevent blocking the UI with 22 external API calls."""
    return [
        {**get_market_prices(crop, use_live=False), "crop": crop}
        for crop in BASE_PRICES.keys()
    ]
