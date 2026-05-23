"""
Soil moisture API routes - returns simulated soil moisture data.
"""
from fastapi import APIRouter, Depends, Query
from app.core.security import get_current_user
import random

router = APIRouter()


@router.get("")
async def get_soil_moisture(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
    lang: str = Query("en", description="Language code"),
    current_user=Depends(get_current_user),
):
    """
    Get soil moisture estimates for given coordinates.
    Returns multi-depth soil moisture readings and recommendations.
    """
    # Simulated soil moisture data (would integrate with NASA SMAP API in production)
    moisture_surface = round(random.uniform(20, 65), 1)
    moisture_10cm = round(random.uniform(25, 70), 1)
    moisture_30cm = round(random.uniform(30, 75), 1)
    moisture_60cm = round(random.uniform(35, 80), 1)

    def classify(m):
        if m < 25:
            return "Very Dry"
        elif m < 40:
            return "Dry"
        elif m < 55:
            return "Optimal"
        elif m < 70:
            return "Moist"
        return "Saturated"

    surface_class = classify(moisture_surface)
    
    advice_data = {
        "Very Dry": {
            "en": "Immediate irrigation required. Crops are under severe water stress.",
            "ta": "உடனடி நீர் பாசனம் தேவை. பயிர்கள் கடுமையான நீர் அழுத்தத்தில் உள்ளன.",
            "hi": "तत्काल सिंचाई की आवश्यकता है। फसलें गंभीर जल तनाव में हैं।",
            "te": "తక్షణ నీటి పారుదల అవసరం. పంటలు తీవ్రమైన నీటి ఎద్దడిలో ఉన్నాయి."
        },
        "Dry": {
            "en": "Irrigation recommended within 1–2 days. Monitor closely.",
            "ta": "1-2 நாட்களுக்குள் நீர் பாசனம் செய்ய பரிந்துரைக்கப்படுகிறது. உன்னிப்பாகக் கவனிக்கவும்.",
            "hi": "1-2 दिनों के भीतर सिंचाई की सिफारिश की जाती है। बारीकी से निगरानी करें।",
            "te": "1-2 రోజుల్లో నీటి పారుదల సిఫార్సు చేయబడింది. నిశితంగా గమనించండి."
        },
        "Optimal": {
            "en": "Soil moisture is ideal. No irrigation needed. Continue regular monitoring.",
            "ta": "மண் ஈரப்பதம் சிறப்பாக உள்ளது. நீர் பாசனம் தேவையில்லை. தொடர்ந்து கண்காணிக்கவும்.",
            "hi": "मिट्टी की नमी आदर्श है। सिंचाई की आवश्यकता नहीं है। नियमित निगरानी जारी रखें।",
            "te": "నేల తేమ ఆదర్శంగా ఉంది. నీటి పారుదల అవసరం లేదు. క్రమం తప్పకుండా పర్యవేక్షించడం కొనసాగించండి."
        },
        "Moist": {
            "en": "Adequate moisture. Skip next irrigation cycle. Monitor for waterlogging.",
            "ta": "போதுமான ஈரப்பதம் உள்ளது. அடுத்த நீர் பாசனத்தைத் தவிர்க்கவும். நீர் தேங்குவதைக் கவனிக்கவும்.",
            "hi": "पर्याप्त नमी है। अगले सिंचाई चक्र को छोड़ दें। जलभराव की निगरानी करें।",
            "te": "తగినంత తేమ ఉంది. తదుపరి నీటి పారుదల చక్రాన్ని దాటవేయండి. నీరు నిలిచిపోకుండా చూసుకోండి."
        },
        "Saturated": {
            "en": "Soil is waterlogged. Improve drainage immediately. Avoid heavy machinery.",
            "ta": "மண் தண்ணீரில் மூழ்கியுள்ளது. வடிகால் வசதியை உடனடியாக மேம்படுத்தவும்.",
            "hi": "मिट्टी जलमग्न है। तुरंत जल निकासी में सुधार करें। भारी मशीनरी से बचें।",
            "te": "నేల నీటితో నిండిపోయింది. వెంటనే డ్రైనేజీని మెరుగుపరచండి. భారీ యంత్రాలను నివారించండి."
        }
    }

    notes = {
        "en": "Data is estimated. For precise readings, use soil moisture sensors.",
        "ta": "தரவு மதிப்பிடப்பட்டது. துல்லியமான அளவீடுகளுக்கு, மண் ஈரப்பதம் சென்சார்களைப் பயன்படுத்தவும்.",
        "hi": "डेटा अनुमानित है। सटीक रीडिंग के लिए, मिट्टी की नमी सेंसर का उपयोग करें।",
        "te": "డేటా అంచనా వేయబడింది. ఖచ్చితమైన రీడింగుల కోసం, నేల తేమ సెన్సార్లను ఉపయోగించండి."
    }

    lang_key = lang if lang in ["en", "ta", "hi", "te"] else "en"

    return {
        "location": {"lat": lat, "lon": lon},
        "moisture_readings": {
            "surface_0_5cm": {"value": moisture_surface, "unit": "%", "status": surface_class},
            "depth_10cm": {"value": moisture_10cm, "unit": "%", "status": classify(moisture_10cm)},
            "depth_30cm": {"value": moisture_30cm, "unit": "%", "status": classify(moisture_30cm)},
            "depth_60cm": {"value": moisture_60cm, "unit": "%", "status": classify(moisture_60cm)},
        },
        "overall_status": surface_class,
        "irrigation_advice": advice_data[surface_class][lang_key],
        "next_check_hours": 24 if surface_class in ["Optimal", "Moist"] else 6,
        "note": notes[lang_key],
    }
