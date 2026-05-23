"""
Crop recommendation service: model inference and crop-specific advice.
"""
import numpy as np
from typing import Dict, Any


CROP_ADVICE = {
    "rice": {
        "cultivation_tips": "Transplant seedlings in rows 20cm apart in puddled fields. Maintain 2-5cm water level during vegetative stage. Apply split doses of nitrogen fertilizer.",
        "watering_schedule": "Flood irrigation every 3 days; maintain 2-5cm standing water during growing season. Drain fields 2 weeks before harvest.",
        "estimated_yield": "4–6 tonnes/hectare",
        "best_season": "Kharif (June–November)",
    },
    "maize": {
        "cultivation_tips": "Sow seeds 3–5cm deep in rows 60–75cm apart with 20–25cm spacing within rows. Apply basal dose of NPK before sowing. Thin to one plant per hill after germination.",
        "watering_schedule": "Irrigate at sowing, knee-high stage, tasseling, and grain-fill stages. Avoid water stress during silking. 5-7 day intervals in dry periods.",
        "estimated_yield": "5–8 tonnes/hectare",
        "best_season": "Kharif (June–September) or Spring (Feb–May)",
    },
    "chickpea": {
        "cultivation_tips": "Sow seeds 8–10cm deep in rows 30cm apart. Treat seeds with Rhizobium culture before sowing. Avoid waterlogged conditions.",
        "watering_schedule": "Chickpea is drought-tolerant. One irrigation at pre-flowering and pod-filling stages is sufficient. Avoid over-irrigation.",
        "estimated_yield": "1.5–2.5 tonnes/hectare",
        "best_season": "Rabi (October–March)",
    },
    "kidneybeans": {
        "cultivation_tips": "Sow seeds 5cm deep in rows 45–60cm apart. Inoculate with Rhizobium. Provide support structures for climbing varieties.",
        "watering_schedule": "Irrigate at sowing, flowering, and pod development. Avoid water-logging. 7–10 day intervals during dry spells.",
        "estimated_yield": "1.5–2.5 tonnes/hectare",
        "best_season": "Kharif (June–September)",
    },
    "pigeonpeas": {
        "cultivation_tips": "Sow seeds 3–4cm deep in rows 60–90cm apart. Inter-crop with short-duration cereals. Requires well-drained soils.",
        "watering_schedule": "Pigeonpeas are drought-resistant. Irrigate at flowering and pod-filling stages only if rainfall is insufficient.",
        "estimated_yield": "1–2 tonnes/hectare",
        "best_season": "Kharif (June–November)",
    },
    "mothbeans": {
        "cultivation_tips": "Sow seeds 3–4cm deep in rows 30–45cm apart. Best suited for arid and semi-arid regions with sandy soils.",
        "watering_schedule": "Highly drought-tolerant. One light irrigation at flowering if there is no rain. Avoid waterlogging.",
        "estimated_yield": "0.5–1.2 tonnes/hectare",
        "best_season": "Kharif (July–September)",
    },
    "mungbean": {
        "cultivation_tips": "Sow seeds 3–4cm deep in rows 30–45cm apart. Fast-growing — ready in 60–90 days. Inoculate with Rhizobium for better yield.",
        "watering_schedule": "Requires 2–3 irrigations. Irrigate at germination, flowering, and pod-filling. Sensitive to waterlogging.",
        "estimated_yield": "1–1.5 tonnes/hectare",
        "best_season": "Kharif (June–August) or Spring (March–May)",
    },
    "blackgram": {
        "cultivation_tips": "Sow seeds 3–5cm deep in rows 30–45cm apart. Prefers well-drained loamy soils. Apply phosphorus-rich fertilizer at sowing.",
        "watering_schedule": "Irrigate at flowering and pod-filling stages. 2–3 irrigations total. Avoid excess water.",
        "estimated_yield": "1–1.5 tonnes/hectare",
        "best_season": "Kharif (June–September) or Rabi (Oct–Jan)",
    },
    "lentil": {
        "cultivation_tips": "Sow seeds 4–5cm deep in rows 25–30cm apart. Requires cool temperatures and well-drained soils. Apply phosphorus at sowing.",
        "watering_schedule": "Pre-sowing irrigation followed by one irrigation at flowering. Generally rainfed; avoid excess moisture.",
        "estimated_yield": "1–1.5 tonnes/hectare",
        "best_season": "Rabi (October–March)",
    },
    "pomegranate": {
        "cultivation_tips": "Plant saplings 5×5m apart in pits. Prune to maintain shape and improve air circulation. Apply FYM 20–25kg/plant annually.",
        "watering_schedule": "Drip irrigation every 2–3 days. Increase during fruit development. Water stress during flowering improves fruit set.",
        "estimated_yield": "20–25 tonnes/hectare",
        "best_season": "Planting in Feb–March or Sep–October; Fruits in 2nd–3rd year",
    },
    "banana": {
        "cultivation_tips": "Plant suckers in pits of 45×45×45cm at 1.8×1.8m spacing. Apply heavy organic manure. Desuckering to maintain 1–2 followers per plant.",
        "watering_schedule": "High water demand. Irrigate every 4–5 days. Drip irrigation saves 40% water. Critical stages: shooting and fruit filling.",
        "estimated_yield": "30–40 tonnes/hectare",
        "best_season": "Plant year-round; harvested 9–12 months after planting",
    },
    "mango": {
        "cultivation_tips": "Plant grafted saplings at 10×10m spacing. Apply NPK 1kg/tree annually. Prune after harvest to maintain canopy.",
        "watering_schedule": "Young trees every 3 days; mature trees before flowering and after fruit set. Withhold water in winter to induce flowering.",
        "estimated_yield": "10–20 tonnes/hectare",
        "best_season": "Fruits April–June; Plant saplings during monsoon (June–July)",
    },
    "grapes": {
        "cultivation_tips": "Train vines on bower or trellis system. Prune annually. Apply 500g NPK per vine. Thin bunches for quality fruit.",
        "watering_schedule": "Drip irrigation; daily in summer, every 2–3 days otherwise. Withhold 4 weeks before harvest for sugar concentration.",
        "estimated_yield": "15–25 tonnes/hectare",
        "best_season": "Harvest January–April; Pruning in October–November",
    },
    "watermelon": {
        "cultivation_tips": "Sow 3 seeds per hill in raised beds, thin to 1 plant. Spacing 2×2m. Apply drip fertigation. Provide proper weed control.",
        "watering_schedule": "Irrigate at planting, vine running, flowering, and fruit development. Reduce water 7 days before harvest for sweetness.",
        "estimated_yield": "25–35 tonnes/hectare",
        "best_season": "Summer (February–May)",
    },
    "muskmelon": {
        "cultivation_tips": "Sow in raised beds 2×1m apart. Prune to 2–3 secondary branches. Support fruits with nets to prevent drooping.",
        "watering_schedule": "Regular drip irrigation; reduce water as fruit matures to improve sweetness. Avoid wetting foliage.",
        "estimated_yield": "15–20 tonnes/hectare",
        "best_season": "Summer (February–May)",
    },
    "apple": {
        "cultivation_tips": "Plant grafted trees at 4×4m spacing in hilly terrain. Apply FYM 30–40kg/tree. Annual pruning to maintain canopy shape.",
        "watering_schedule": "Irrigation critical at bud break, fruit development, and before harvest. Monthly irrigations; avoid waterlogging.",
        "estimated_yield": "20–30 tonnes/hectare",
        "best_season": "Fruits June–September in hills; Plant October–November",
    },
    "orange": {
        "cultivation_tips": "Plant budded saplings 6×6m apart. Apply 2–3kg NPK per tree annually. Deblossoming in first 2 years for vigorous growth.",
        "watering_schedule": "Regular irrigation every 7–10 days. Drip irrigation preferred. Water stress at flowering induces uniform blooming.",
        "estimated_yield": "15–25 tonnes/hectare",
        "best_season": "Harvest November–February; Plant July–August",
    },
    "papaya": {
        "cultivation_tips": "Plant papaya in pits 60×60×60cm; spacing 2×2m. Fast-growing — fruits in 9–10 months. Stake plants in windy areas.",
        "watering_schedule": "Irrigate every 5–7 days; more frequent in summer. Avoid waterlogging — roots are very sensitive.",
        "estimated_yield": "30–50 tonnes/hectare",
        "best_season": "Plant Feb–March or Sep–October; Year-round fruiting",
    },
    "coconut": {
        "cultivation_tips": "Plant seedlings 7.5×7.5m apart in triangular layout. Apply 50kg FYM + NPK per palm annually. Mulch around base.",
        "watering_schedule": "Basin irrigation every 7 days (dry season); drip irrigation 15–20L/palm/day. Critical during dry months (Jan–March).",
        "estimated_yield": "80–120 nuts/palm/year (8–10 tonnes copra/ha)",
        "best_season": "Plant June–September; Year-round fruiting after 4–5 years",
    },
    "cotton": {
        "cultivation_tips": "Sow Bt cotton seeds 3–4cm deep in ridges 90cm apart with 60cm plant spacing. Apply 150kg N + 60kg P + 60kg K per ha.",
        "watering_schedule": "Irrigate at sowing, thinning, flowering, boll development, and boll opening. 7–10 irrigations total. Avoid water stress at flower budding.",
        "estimated_yield": "2–3 tonnes seed cotton/hectare",
        "best_season": "Kharif (May–November)",
    },
    "jute": {
        "cultivation_tips": "Broadcast seeds at 5–7kg/ha; thin to 5–7cm between plants. Requires humid climate and fertile alluvial soil.",
        "watering_schedule": "Relies on monsoon rainfall. Irrigate at sowing if dry. Waterlogging for a short period is tolerable.",
        "estimated_yield": "2–2.5 tonnes dry fibre/hectare",
        "best_season": "Kharif (March–June sowing); harvested July–August",
    },
    "coffee": {
        "cultivation_tips": "Plant seedlings under shade trees at 3×3m spacing. Apply FYM 10kg + NPK per plant. Prune to cup shape for easy picking.",
        "watering_schedule": "Drip irrigation; 10–15L/plant/day during dry season. Rainfall of 1500–2500mm per year ideal. Withhold water pre-flowering.",
        "estimated_yield": "2–3 tonnes green beans/hectare",
        "best_season": "Harvest November–February; Plant June–August",
    },
}

CROP_ADVICE_TRANSLATIONS = {
    "ta": {
        "rice": {
            "cultivation_tips": "நாற்றுகளை 20 செ.மீ இடைவெளியில் வரிசையாக நடவும். வளரும் பருவத்தில் 2-5 செ.மீ நீர் மட்டத்தை பராமரிக்கவும். நைட்ரஜன் உரத்தை பிரித்து பயன்படுத்தவும்.",
            "watering_schedule": "3 நாட்களுக்கு ஒருமுறை பாசனம் செய்யவும்; அறுவடைக்கு 2 வாரங்களுக்கு முன்பு வயலை வடிகட்டவும்.",
            "estimated_yield": "4–6 டன்/ஹெக்டேர்",
            "best_season": "கார்ப் (ஜூன்–நவம்பர்)",
        },
        "maize": {
            "cultivation_tips": "விதைகளை 3–5 செ.மீ ஆழத்தில் விதைக்கவும். வரிசைக்கு வரிசை 60–75 செ.மீ இடைவெளி விடவும்.",
            "watering_schedule": "விதைக்கும்போது மற்றும் பூக்கும் போது பாசனம் செய்யவும். வறண்ட காலங்களில் 5-7 நாட்கள் இடைவெளி விடவும்.",
            "estimated_yield": "5–8 டன்/ஹெக்டேர்",
            "best_season": "கார்ப் (ஜூன்–செப்டம்பர்) அல்லது வசந்த காலம்",
        },
        # Add more common ones...
    },
    "hi": {
        "rice": {
            "cultivation_tips": "पौधों को 20 सेमी की दूरी पर पंक्तियों में लगाएं। विकास के दौरान 2-5 सेमी जल स्तर बनाए रखें।",
            "watering_schedule": "हर 3 दिन में सिंचाई करें; कटाई से 2 सप्ताह पहले खेतों को सुखा दें।",
            "estimated_yield": "4–6 टन/हेक्टेयर",
            "best_season": "खरीफ (जून-नवंबर)",
        },
    },
    "te": {
        "rice": {
            "cultivation_tips": "మొక్కలను 20 సెం.మీ దూరంలో వరుసలలో నాటండి. పెరుగుదల దశలో 2-5 సెం.మీ నీటి మట్టాన్ని నిర్వహించండి.",
            "watering_schedule": "ప్రతి 3 రోజులకు ఒకసారి నీటి పారుదల; కోతకు 2 వారాల ముందు పొలాలను ఎండబెట్టండి.",
            "estimated_yield": "4–6 టన్నులు/హెక్టారు",
            "best_season": "ఖరీఫ్ (జూన్-నవంబర్)",
        },
    },
}

CONFIDENCE_MSGS = {
    "en": {
        "high": "Strong match for your soil conditions",
        "medium": "Good match, verify soil pH and rainfall",
        "low": "Multiple crops possible — review top 3 alternatives",
        "very_low": "Input values may be unusual — double check readings"
    },
    "ta": {
        "high": "உங்கள் மண் நிலைமைகளுக்கு வலுவான பொருத்தம்",
        "medium": "நல்ல பொருத்தம், மண் pH மற்றும் மழையளவை சரிபார்க்கவும்",
        "low": "பல பயிர்கள் சாத்தியம் - சிறந்த 3 மாற்றுகளை மதிப்பாய்வு செய்யவும்",
        "very_low": "உள்ளீட்டு மதிப்புகள் அசாதாரணமானவை - அளவீடுகளை மீண்டும் சரிபார்க்கவும்"
    },
    "hi": {
        "high": "आपकी मिट्टी की स्थिति के लिए मजबूत मेल",
        "medium": "अच्छा मेल, मिट्टी के पीएच और वर्षा की जांच करें",
        "low": "कई फसलें संभव हैं - शीर्ष 3 विकल्पों की समीक्षा करें",
        "very_low": "इनपुट मान असामान्य हो सकते हैं - रीडिंग की दोबारा जांच करें"
    },
    "te": {
        "high": "మీ నేల పరిస్థితులకు బలమైన సరిపోలిక",
        "medium": "మంచి సరిపోలిక, నేల pH మరియు వర్షపాతాన్ని ధృవీకరించండి",
        "low": "అనేక పంటలు సాధ్యమే — మొదటి 3 ప్రత్యామ్నాయాలను సమీక్షించండి",
        "very_low": "ఇన్‌పుట్ విలువలు అసాధారణంగా ఉండవచ్చు — రీడింగ్‌లను ఒకసారి తనిఖీ చేయండి"
    }
}

from fastapi import HTTPException

# Validation Ranges
RANGES = {
    'N': (0, 140), 'P': (5, 145), 'K': (5, 205),
    'temperature': (8, 44), 'humidity': (14, 100),
    'ph': (3.5, 10), 'rainfall': (20, 300)
}

# Feature Importances
IMPORTANCES = {
    'rainfall': 0.227, 'humidity': 0.211, 'K': 0.181, 
    'P': 0.144, 'N': 0.109, 'temperature': 0.076, 'ph': 0.052
}

# Ideal values for "why_selected" reasoning
CROP_IDEALS = {
    'apple': [20,134,199,22,92,5.9,112], 'banana': [100,82,50,27,80,6.0,104],
    'blackgram': [40,67,19,29,65,7.0,67], 'chickpea': [40,67,80,17,16,7.4,79],
    'coconut': [21,16,30,27,94,5.8,175], 'coffee': [101,28,30,25,58,6.5,158],
    'cotton': [120,40,20,24,82,6.5,80], 'grapes': [23,132,200,24,82,6.0,69],
    'jute': [80,40,40,25,80,6.5,175], 'kidneybeans': [20,67,20,20,21,5.7,105],
    'lentil': [18,68,19,24,64,6.9,45], 'maize': [80,48,50,22,65,6.5,60],
    'mango': [20,27,30,31,50,6.0,94], 'mothbeans': [21,48,20,28,54,7.0,51],
    'mungbean': [20,40,20,28,85,6.5,48], 'muskmelon': [100,17,50,29,92,6.5,25],
    'orange': [20,16,10,22,92,7.0,110], 'papaya': [50,59,50,34,92,6.5,143],
    'pigeonpeas': [20,67,20,28,49,6.0,149], 'pomegranate': [18,18,41,22,90,6.0,107],
    'rice': [90,42,43,21,82,6.5,203], 'watermelon': [99,59,50,25,85,6.5,51]
}

def get_confidence_info(confidence: float, lang: str = "en") -> tuple:
    msgs = CONFIDENCE_MSGS.get(lang, CONFIDENCE_MSGS["en"])
    if confidence >= 80:
        return "high", msgs["high"]
    elif confidence >= 50:
        return "medium", msgs["medium"]
    elif confidence >= 30:
        return "low", msgs["low"]
    else:
        return "very_low", msgs["very_low"]

def get_why_selected(crop_name: str, inputs: list, lang: str = "en") -> str:
    crop_key = crop_name.lower().replace(" ", "")
    ideals = CROP_IDEALS.get(crop_key, [0]*7)
    features = ['N','P','K','temperature','humidity','ph','rainfall']
    
    # Feature names localized
    FEAT_NAMES = {
        "en": {"N": "Nitrogen", "P": "Phosphorus", "K": "Potassium", "temperature": "Temperature", "humidity": "Humidity", "ph": "pH level", "rainfall": "Rainfall"},
        "ta": {"N": "நைட்ரஜன்", "P": "பாஸ்பரஸ்", "K": "பொட்டாசியம்", "temperature": "வெப்பநிலை", "humidity": "ஈரப்பதம்", "ph": "pH அளவு", "rainfall": "மழையளவு"},
        "hi": {"N": "नाइट्रोजन", "P": "फास्फोरस", "K": "पोटेशियम", "temperature": "तापमान", "humidity": "आर्द्रता", "ph": "पीएच स्तर", "rainfall": "वर्षा"},
        "te": {"N": "నైట్రోజన్", "P": "భాస్వరం", "K": "పొటాషియం", "temperature": "ఉష్ణోగ్రత", "humidity": "తేమ", "ph": "pH స్థాయి", "rainfall": "వర్షపాతం"}
    }
    
    names = FEAT_NAMES.get(lang, FEAT_NAMES["en"])
    match_word = {"en": "match", "ta": "பொருந்துகிறது", "hi": "मेल खाता है", "te": "సరిపోతుంది"}.get(lang, "match")
    
    scores = []
    for i, (feat, val) in enumerate(zip(features, inputs)):
        ideal = ideals[i]
        sim = 1.0 - (abs(val - ideal) / (max(ideal, 1) * 2))
        weighted = max(0, sim) * IMPORTANCES.get(feat, 0.1)
        scores.append((feat, weighted, val))
    
    scores.sort(key=lambda x: x[1], reverse=True)
    top2 = scores[:2]
    
    parts = []
    for feat, _, val in top2:
        unit = ""
        if feat == 'rainfall': unit = "mm"
        elif feat == 'humidity': unit = "%"
        elif feat == 'temperature': unit = "°C"
        
        name = names.get(feat, feat)
        parts.append(f"{name} ({val:.1f}{unit})")
    
    sep = {"en": " and ", "ta": " மற்றும் ", "hi": " और ", "te": " మరియు "}.get(lang, " & ")
    return f"{sep.join(parts)} {match_word}"

from fastapi import HTTPException

# Validation Ranges
RANGES = {
    'N': (0, 140), 'P': (5, 145), 'K': (5, 205),
    'temperature': (8, 44), 'humidity': (14, 100),
    'ph': (3.5, 10), 'rainfall': (20, 300)
}

# Feature Importances
IMPORTANCES = {
    'rainfall': 0.227, 'humidity': 0.211, 'K': 0.181, 
    'P': 0.144, 'N': 0.109, 'temperature': 0.076, 'ph': 0.052
}

# Ideal values for "why_selected" reasoning
CROP_IDEALS = {
    'apple': [20,134,199,22,92,5.9,112], 'banana': [100,82,50,27,80,6.0,104],
    'blackgram': [40,67,19,29,65,7.0,67], 'chickpea': [40,67,80,17,16,7.4,79],
    'coconut': [21,16,30,27,94,5.8,175], 'coffee': [101,28,30,25,58,6.5,158],
    'cotton': [120,40,20,24,82,6.5,80], 'grapes': [23,132,200,24,82,6.0,69],
    'jute': [80,40,40,25,80,6.5,175], 'kidneybeans': [20,67,20,20,21,5.7,105],
    'lentil': [18,68,19,24,64,6.9,45], 'maize': [80,48,50,22,65,6.5,60],
    'mango': [20,27,30,31,50,6.0,94], 'mothbeans': [21,48,20,28,54,7.0,51],
    'mungbean': [20,40,20,28,85,6.5,48], 'muskmelon': [100,17,50,29,92,6.5,25],
    'orange': [20,16,10,22,92,7.0,110], 'papaya': [50,59,50,34,92,6.5,143],
    'pigeonpeas': [20,67,20,28,49,6.0,149], 'pomegranate': [18,18,41,22,90,6.0,107],
    'rice': [90,42,43,21,82,6.5,203], 'watermelon': [99,59,50,25,85,6.5,51]
}

def predict_crop(model, label_map: dict, data, lang: str = "en") -> Dict[str, Any]:
    inputs = [data.N, data.P, data.K, data.temperature, data.humidity, data.ph, data.rainfall]
    
    # 1. Validation
    for key, (low, high) in RANGES.items():
        val = getattr(data, key)
        if val < low or val > high:
            raise HTTPException(status_code=422, detail=f"Value {val} out of range")

    # 2. Input Quality
    unusual_count = 0
    borderline_count = 0
    for key, (low, high) in RANGES.items():
        val = getattr(data, key)
        buffer = (high - low) * 0.1
        if val < low + buffer or val > high - buffer:
            borderline_count += 1
        center = (low + high) / 2
        span = high - low
        if abs(val - center) > span * 0.4:
            unusual_count += 1
            
    input_quality = "normal"
    if unusual_count >= 3: input_quality = "unusual"
    elif borderline_count >= 1: input_quality = "borderline"

    # 3. Inference
    X = np.array([inputs])
    predicted_index = int(model.predict(X)[0])
    recommended_crop = label_map.get(predicted_index, "unknown")
    proba = model.predict_proba(X)[0]

    # 4. Top-3
    top_indices = np.argsort(proba)[::-1][:3]
    top_3 = []
    for rank, idx in enumerate(top_indices):
        crop = label_map.get(int(idx), "unknown")
        conf = round(float(proba[idx]) * 100, 2)
        level, _ = get_confidence_info(conf, lang)
        top_3.append({
            "rank": rank + 1, "crop": crop, "confidence": conf,
            "confidence_level": level, "why_selected": get_why_selected(crop, inputs, lang)
        })

    main_conf = round(float(proba[predicted_index]) * 100, 2)
    level, message = get_confidence_info(main_conf, lang)
    advice = get_crop_advice(recommended_crop, lang)

    return {
        "recommended_crop": recommended_crop, "confidence": main_conf,
        "confidence_level": level, "confidence_message": message,
        "top_3": top_3, "input_quality": input_quality, **advice
    }

def get_crop_advice(crop_name: str, lang: str = "en") -> Dict[str, str]:
    lang_db = CROP_ADVICE_TRANSLATIONS.get(lang, {})
    advice = lang_db.get(crop_name.lower())
    if not advice:
        advice = CROP_ADVICE.get(crop_name.lower())
    
    if not advice:
        return {
            "cultivation_tips": "Standard practices.", "watering_schedule": "Standard irrigation.",
            "estimated_yield": "Variable.", "best_season": "Regional."
        }
    return advice
