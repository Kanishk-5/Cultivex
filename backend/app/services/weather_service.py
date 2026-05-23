"""
Weather service: fetches from OpenWeatherMap and generates farming advice.
"""
import httpx
from typing import Dict, Any, List
from app.core.config import settings


FARMING_ADVICE_DATA = {
    "heavy_rain": {
        "en": "Heavy rainfall expected. Avoid field operations and ensure proper drainage channels are clear. Delay fertilizer application.",
        "ta": "கனமழை எதிர்பார்க்கப்படுகிறது. வயல் வேலைகளைத் தவிர்க்கவும் மற்றும் வடிகால் வாய்க்கால்கள் தெளிவாக இருப்பதை உறுதி செய்யவும். உரமிடுவதைத் தள்ளிப்போடுங்கள்.",
        "hi": "भारी बारिश की संभावना है। खेतों में काम करने से बचें और जल निकासी सुनिश्चित करें। उर्वरक डालने में देरी करें।",
        "te": "భారీ వర్షపాతం నమోదయ్యే అవకాశం ఉంది. పొలంలో పనులను నివారించండి మరియు డ్రైనేజీ కాలువలు సాఫీగా ఉండేలా చూసుకోండి. ఎరువులు వేయడం ఆలస్యం చేయండి."
    },
    "good_rain": {
        "en": "Good rainfall expected in the next 3 days. Excellent time for transplanting and sowing. Delay irrigation.",
        "ta": "அடுத்த 3 நாட்களில் நல்ல மழை எதிர்பார்க்கப்படுகிறது. நாற்று நடவு மற்றும் விதைப்பு செய்ய சிறந்த நேரம். நீர் பாசனத்தைத் தள்ளிப்போடுங்கள்.",
        "hi": "अगले 3 दिनों में अच्छी बारिश की संभावना है। रोपाई और बुवाई के लिए बेहतरीन समय। सिंचाई में देरी करें।",
        "te": "తదుపరి 3 రోజుల్లో మంచి వర్షపాతం నమోదయ్యే అవకాశం ఉంది. నాట్లు వేయడానికి మరియు విత్తడానికి ఇది ఉత్తమ సమయం. నీటి పారుదలని ఆలస్యం చేయండి."
    },
    "heat_stress": {
        "en": "Heat stress alert. Irrigate early morning or evening. Consider shade nets for sensitive crops. Harvest mature produce promptly.",
        "ta": "வெப்ப அழுத்தம் எச்சரிக்கை. அதிகாலை அல்லது மாலை வேளையில் நீர் பாய்ச்சவும். உணர்திறன் கொண்ட பயிர்களுக்கு நிழல் வலைகளைப் பயன்படுத்தவும்.",
        "hi": "गर्मी के तनाव का अलर्ट। सुबह जल्दी या शाम को सिंचाई करें। संवेदनशील फसलों के लिए छाया जाल का उपयोग करें।",
        "te": "వేడి ఒత్తిడి హెచ్చరిక. ఉదయాన్నే లేదా సాయంత్రం నీరు పెట్టండి. సున్నితమైన పంటలకు నీడ నెట్లను పరిగణించండి."
    },
    "cold_wave": {
        "en": "Cold wave conditions. Protect nursery seedlings with row covers. Avoid transplanting. Delay irrigation in morning.",
        "ta": "குளிர் அலை நிலைமைகள். நாற்றுக்களை உறைகளால் பாதுகாக்கவும். நடவு செய்வதைத் தவிர்க்கவும். காலையில் நீர் பாய்ச்சுவதைத் தள்ளிப்போடுங்கள்.",
        "hi": "शीत लहर की स्थिति। नर्सरी के पौधों को ढककर सुरक्षित करें। रोपाई से बचें। सुबह सिंचाई में देरी करें।",
        "te": "శీతల గాలులు వీచే అవకాశం ఉంది. నర్సరీ మొలకలను కవర్లతో రక్షించండి. నాట్లు వేయడం నివారించండి. ఉదయం నీటి పారుదలని ఆలస్యం చేయండి."
    },
    "high_humidity": {
        "en": "High humidity may promote fungal diseases. Apply preventive fungicide sprays. Improve field ventilation.",
        "ta": "அதிக ஈரப்பதம் பூஞ்சை நோய்களை ஊக்குவிக்கலாம். தடுப்பு பூஞ்சைக் கொல்லி மருந்துகளைத் தெளிக்கவும். வயல் காற்றோட்டத்தை மேம்படுத்தவும்.",
        "hi": "अधिक नमी से फंगल रोग बढ़ सकते हैं। निवारक कवकनाशी स्प्रे करें। खेत में वेंटिलेशन में सुधार करें।",
        "te": "అధిక తేమ వల్ల ఫంగల్ వ్యాధులు వచ్చే అవకాశం ఉంది. నివారణ ఫంగిసైడ్ స్ప్రేలను ఉపయోగించండి. గాలి వెలుతురును మెరుగుపరచండి."
    },
    "strong_winds": {
        "en": "Strong winds forecast. Support tall plants and stake young trees. Avoid spraying pesticides — spray drift risk.",
        "ta": "பலத்த காற்று முன்னறிவிப்பு. உயரமான பயிர்களுக்கு ஆதரவு அளிக்கவும். பூச்சிக்கொல்லி மருந்துகளைத் தெளிப்பதைத் தவிர்க்கவும்.",
        "hi": "तेज हवाओं का पूर्वानुमान। ऊंचे पौधों को सहारा दें। कीटनाशकों का छिड़काव करने से बचें - बहाव का खतरा।",
        "te": "బలమైన గాలులు వీచే అవకాశం ఉంది. ఎత్తైన మొక్కలకు మద్దతు ఇవ్వండి. పురుగుమందులను పిచికారీ చేయడం మానుకోండి."
    },
    "favorable": {
        "en": "Weather conditions are favorable for general farming operations. Good time for routine crop management activities.",
        "ta": "பொதுவான விவசாய வேலைகளுக்கு வானிலை சாதகமாக உள்ளது. வழக்கமான பயிர் மேலாண்மை நடவடிக்கைகளுக்கு இது ஒரு நல்ல நேரம்.",
        "hi": "सामान्य खेती कार्यों के लिए मौसम अनुकूल है। नियमित फसल प्रबंधन गतिविधियों के लिए अच्छा समय है।",
        "te": "సాధారణ వ్యవసాయ పనులకు వాతావరణ పరిస్థితులు అనుకూలంగా ఉన్నాయి. సాధారణ పంట నిర్వహణ కార్యకలాపాలకు ఇది మంచి సమయం."
    }
}

FARMING_ADVICE_RULES = [
    {"condition": lambda d: d.get("rain_3day", 0) > 40, "key": "heavy_rain"},
    {"condition": lambda d: d.get("rain_3day", 0) > 20, "key": "good_rain"},
    {"condition": lambda d: d.get("temp_max", 25) > 38, "key": "heat_stress"},
    {"condition": lambda d: d.get("temp_min", 20) < 10, "key": "cold_wave"},
    {"condition": lambda d: d.get("humidity_avg", 60) > 85, "key": "high_humidity"},
    {"condition": lambda d: d.get("wind_speed", 5) > 15, "key": "strong_winds"},
    {"condition": lambda d: True, "key": "favorable"},
]


def get_farming_advice(forecast_summary: Dict, lang: str = "en") -> str:
    """Generate localized farming advice based on forecast summary."""
    lang_key = lang if lang in ["en", "ta", "hi", "te"] else "en"
    for rule in FARMING_ADVICE_RULES:
        if rule["condition"](forecast_summary):
            return FARMING_ADVICE_DATA[rule["key"]][lang_key]
    return FARMING_ADVICE_DATA["favorable"][lang_key]


def get_weather_icon(icon_code: str) -> str:
    """Map OpenWeatherMap icon code to emoji."""
    icons = {
        "01d": "☀️", "01n": "🌙", "02d": "⛅", "02n": "🌛",
        "03d": "☁️", "03n": "☁️", "04d": "☁️", "04n": "☁️",
        "09d": "🌧️", "09n": "🌧️", "10d": "🌦️", "10n": "🌧️",
        "11d": "⛈️", "11n": "⛈️", "13d": "❄️", "13n": "❄️",
        "50d": "🌫️", "50n": "🌫️",
    }
    return icons.get(icon_code, "🌤️")


async def fetch_weather(lat: float, lon: float, lang: str = "en") -> Dict[str, Any]:
    """
    Fetch weather data from OpenWeatherMap and build farming-oriented response.
    Falls back to simulated data if API key is not set.
    """
    api_key = settings.OPENWEATHER_API_KEY

    if not api_key:
        return _get_simulated_weather(lat, lon, lang)

    async with httpx.AsyncClient(timeout=10.0) as client:
        # Current weather
        current_resp = await client.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"lat": lat, "lon": lon, "appid": api_key, "units": "metric", "lang": lang},
        )
        current_resp.raise_for_status()
        current = current_resp.json()

        # 5-day forecast (3-hour intervals)
        forecast_resp = await client.get(
            "https://api.openweathermap.org/data/2.5/forecast",
            params={"lat": lat, "lon": lon, "appid": api_key, "units": "metric", "lang": lang},
        )
        forecast_resp.raise_for_status()
        forecast_data = forecast_resp.json()

    # Process daily forecast grouping
    daily_map: Dict[str, Dict] = {}
    for item in forecast_data.get("list", []):
        date_str = item["dt_txt"][:10]
        if date_str not in daily_map:
            daily_map[date_str] = {
                "date": date_str,
                "temps": [],
                "humidity": [],
                "rain": 0,
                "description": item["weather"][0]["description"].title(),
                "icon": get_weather_icon(item["weather"][0]["icon"]),
            }
        daily_map[date_str]["temps"].append(item["main"]["temp"])
        daily_map[date_str]["humidity"].append(item["main"]["humidity"])
        if "rain" in item:
            daily_map[date_str]["rain"] += item["rain"].get("3h", 0)

    forecast_list = []
    for day_data in list(daily_map.values())[:7]:
        forecast_list.append({
            "date": day_data["date"],
            "temp_max": round(max(day_data["temps"]), 1),
            "temp_min": round(min(day_data["temps"]), 1),
            "humidity": round(sum(day_data["humidity"]) / len(day_data["humidity"]), 0),
            "rain": round(day_data["rain"], 1),
            "description": day_data["description"],
            "icon": day_data["icon"],
        })

    # Summary for advice calculation
    rain_3day = sum(d["rain"] for d in forecast_list[:3])
    summary = {
        "rain_3day": rain_3day,
        "temp_max": max(d["temp_max"] for d in forecast_list[:3]) if forecast_list else 25,
        "temp_min": min(d["temp_min"] for d in forecast_list[:3]) if forecast_list else 15,
        "humidity_avg": sum(d["humidity"] for d in forecast_list) / len(forecast_list) if forecast_list else 60,
        "wind_speed": current.get("wind", {}).get("speed", 5),
    }

    return {
        "location": current.get("name", "Unknown"),
        "current": {
            "temperature": round(current["main"]["temp"], 1),
            "feels_like": round(current["main"]["feels_like"], 1),
            "humidity": current["main"]["humidity"],
            "wind_speed": round(current.get("wind", {}).get("speed", 0), 1),
            "description": current["weather"][0]["description"].title(),
            "icon": get_weather_icon(current["weather"][0]["icon"]),
            "pressure": current["main"]["pressure"],
        },
        "forecast": forecast_list,
        "farming_advice": get_farming_advice(summary, lang),
    }


def _get_simulated_weather(lat: float, lon: float, lang: str = "en") -> Dict[str, Any]:
    """Return simulated weather data when API key is not configured."""
    import random
    base_temp = 28 + random.uniform(-5, 5)
    forecast = []
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    icons = ["☀️", "⛅", "🌦️", "☀️", "🌧️", "☁️", "☀️"]
    descs = ["Clear Sky", "Partly Cloudy", "Light Rain", "Sunny", "Moderate Rain", "Overcast", "Sunny"]

    from datetime import date, timedelta
    for i in range(7):
        d = date.today() + timedelta(days=i)
        rain = random.uniform(0, 15) if i in [2, 4] else random.uniform(0, 3)
        forecast.append({
            "date": d.strftime("%Y-%m-%d"),
            "temp_max": round(base_temp + random.uniform(1, 4), 1),
            "temp_min": round(base_temp - random.uniform(3, 8), 1),
            "humidity": round(random.uniform(55, 85), 0),
            "rain": round(rain, 1),
            "description": descs[i],
            "icon": icons[i],
        })

    summary = {
        "rain_3day": sum(d["rain"] for d in forecast[:3]),
        "temp_max": max(d["temp_max"] for d in forecast[:3]),
        "temp_min": min(d["temp_min"] for d in forecast[:3]),
        "humidity_avg": sum(d["humidity"] for d in forecast) / 7,
        "wind_speed": random.uniform(2, 12),
    }

    return {
        "location": f"Location ({lat:.2f}, {lon:.2f})",
        "current": {
            "temperature": round(base_temp, 1),
            "feels_like": round(base_temp - 1.5, 1),
            "humidity": 68,
            "wind_speed": round(summary["wind_speed"], 1),
            "description": "Partly Cloudy",
            "icon": "⛅",
            "pressure": 1013,
        },
        "forecast": forecast,
        "farming_advice": get_farming_advice(summary, lang),
        "note": "Add OPENWEATHER_API_KEY in .env for live weather data.",
    }


async def search_location(query: str) -> List[Dict[str, Any]]:
    """Search for locations using OpenWeatherMap Geocoding API."""
    api_key = settings.OPENWEATHER_API_KEY
    if not api_key:
        return [{"name": "Mumbai", "lat": 19.0760, "lon": 72.8777, "country": "IN", "state": "Maharashtra"}]

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(
            "https://api.openweathermap.org/geo/1.0/direct",
            params={"q": query, "limit": 5, "appid": api_key},
        )
        resp.raise_for_status()
        return resp.json()
