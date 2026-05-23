"""
Disease detection service: image preprocessing and CNN inference.
Supports the 38-class PlantVillage model (plant_disease_recog_model_pwp.keras).
"""
import numpy as np
from io import BytesIO
from PIL import Image
from typing import Dict, Any, List

# ── PlantVillage 39-class labels ──────────────────────────────────────────────
# Ordered exactly as the model was trained (alphabetical by class folder name).
# The model (plant_disease_recog_model_pwp.keras) has 39 output classes:
# 38 PlantVillage classes + 1 Background class.
# Input shape: 160x160x3
DISEASE_CLASSES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Corn_(maize)___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch",
    "Strawberry___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
    "Background_without_leaves",
]

# ── Treatment database ────────────────────────────────────────────────────────
TREATMENT_DB = {
    "Apple___Apple_scab": {
        "organic_treatment": "Apply neem oil spray (5ml/L water) every 7 days. Remove and destroy infected leaves. Use copper-based fungicide spray.",
        "chemical_treatment": "Spray Mancozeb (2g/L) or Captan (2.5g/L) at 10-day intervals starting at bud break.",
        "prevention_tips": "Plant scab-resistant varieties. Ensure good air circulation by pruning. Rake and destroy fallen leaves.",
    },
    "Apple___Black_rot": {
        "organic_treatment": "Prune and destroy infected wood during dormancy. Apply Bordeaux mixture (1%) every 10 days.",
        "chemical_treatment": "Spray Captan (0.2%) or Thiophanate-methyl (0.1%) at regular intervals during growing season.",
        "prevention_tips": "Remove mummified fruits. Avoid wounding trees. Maintain tree vigor with proper fertilization.",
    },
    "Apple___Cedar_apple_rust": {
        "organic_treatment": "Remove nearby red cedar trees if possible. Apply sulfur-based fungicide sprays.",
        "chemical_treatment": "Spray Myclobutanil or Triadimefon at pink bud stage and repeat every 7–10 days.",
        "prevention_tips": "Plant rust-resistant apple varieties. Remove galls from cedar trees in late February.",
    },
    "Apple___healthy": {
        "organic_treatment": "No treatment needed. Continue regular organic fertilization and mulching.",
        "chemical_treatment": "No chemical treatment required. Maintain preventive spray schedule.",
        "prevention_tips": "Maintain proper spacing for air circulation. Monitor regularly for early signs of disease.",
    },
    "Blueberry___healthy": {
        "organic_treatment": "No treatment needed. Apply acidic compost and pine bark mulch.",
        "chemical_treatment": "No treatment needed. Preventive copper spray if in disease-prone areas.",
        "prevention_tips": "Maintain soil pH 4.5–5.5. Prune for good air circulation. Avoid overhead irrigation.",
    },
    "Cherry_(including_sour)___Powdery_mildew": {
        "organic_treatment": "Spray diluted neem oil (2%) or potassium bicarbonate solution every 7 days.",
        "chemical_treatment": "Apply Myclobutanil or Sulfur (0.2%) sprays at first sign of infection.",
        "prevention_tips": "Avoid excess nitrogen. Ensure proper spacing. Water at base, not overhead.",
    },
    "Cherry_(including_sour)___healthy": {
        "organic_treatment": "No treatment needed. Maintain with compost and organic mulch.",
        "chemical_treatment": "No treatment required. Dormant oil spray as preventive measure.",
        "prevention_tips": "Prune for open canopy. Monitor for pests and diseases regularly.",
    },
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "organic_treatment": "Rotate crops with non-host plants. Apply compost to improve soil health and plant immunity.",
        "chemical_treatment": "Spray Azoxystrobin or Propiconazole at early infection stage. Repeat every 14 days.",
        "prevention_tips": "Use resistant hybrids. Improve field drainage. Avoid continuous corn cultivation.",
    },
    "Corn_(maize)___Common_rust_": {
        "organic_treatment": "Apply sulfur dust early in the season. Remove and destroy infected plant debris.",
        "chemical_treatment": "Spray Mancozeb (2g/L) or Propiconazole at first rust pustule appearance.",
        "prevention_tips": "Plant rust-resistant corn hybrids. Early planting to avoid peak rust season.",
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "organic_treatment": "Crop rotation with legumes. Apply Trichoderma-based biocontrol at planting.",
        "chemical_treatment": "Spray Mancozeb, Chlorothalonil or Propiconazole when lesions first appear.",
        "prevention_tips": "Use resistant hybrids. Plow crop debris after harvest. Ensure proper plant spacing.",
    },
    "Corn_(maize)___healthy": {
        "organic_treatment": "No treatment required. Apply balanced organic fertilization.",
        "chemical_treatment": "No treatment needed. Preventive foliar spray with micronutrients.",
        "prevention_tips": "Monitor regularly. Ensure adequate plant spacing and soil drainage.",
    },
    "Grape___Black_rot": {
        "organic_treatment": "Spray Bordeaux mixture (1%) at bud burst, pre-bloom, and after bloom.",
        "chemical_treatment": "Apply Mancozeb or Myclobutanil at 7–10 day intervals during wet weather.",
        "prevention_tips": "Remove and destroy mummified berries. Prune for air circulation. Use trellising.",
    },
    "Grape___Esca_(Black_Measles)": {
        "organic_treatment": "No effective organic cure. Remove and burn infected wood. Protect pruning wounds with wood sealant.",
        "chemical_treatment": "Sodium arsenite (where permitted) applied to pruning wounds. Consult local extension.",
        "prevention_tips": "Avoid large pruning wounds. Prune in dry weather. Disinfect pruning tools between plants.",
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "organic_treatment": "Apply Bordeaux mixture at disease initiation. Remove infected leaves promptly.",
        "chemical_treatment": "Spray Copper oxychloride (0.3%) or Mancozeb (0.25%) every 10 days.",
        "prevention_tips": "Maintain proper canopy management. Avoid excessive irrigation. Ensure good drainage.",
    },
    "Grape___healthy": {
        "organic_treatment": "No treatment needed. Apply compost and balanced organic fertilizer.",
        "chemical_treatment": "No treatment required. Preventive spray program during wet season.",
        "prevention_tips": "Prune regularly for canopy management. Monitor for early disease signs.",
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "organic_treatment": "No cure exists. Remove and destroy infected trees immediately to prevent spread.",
        "chemical_treatment": "Control Asian Citrus Psyllid vector with Imidacloprid or Thiamethoxam sprays.",
        "prevention_tips": "Plant certified disease-free nursery trees. Use insect netting in young orchards. Monitor for psyllid insect vector.",
    },
    "Peach___Bacterial_spot": {
        "organic_treatment": "Apply copper-based bactericide (Bordeaux mixture) during dormancy and early growth.",
        "chemical_treatment": "Spray Oxytetracycline or fixed copper at petal fall stage and repeat every 7–10 days.",
        "prevention_tips": "Plant resistant varieties. Avoid overhead irrigation. Prune infected branches with disinfected tools.",
    },
    "Peach___healthy": {
        "organic_treatment": "No treatment needed. Apply compost and balanced organic fertilizer.",
        "chemical_treatment": "No treatment required. Dormant copper spray for prevention.",
        "prevention_tips": "Thin fruits for air circulation. Monitor regularly during wet season.",
    },
    "Pepper,_bell___Bacterial_spot": {
        "organic_treatment": "Spray copper hydroxide (1.5g/L) every 5–7 days. Remove infected plant parts.",
        "chemical_treatment": "Apply fixed copper + Mancozeb mixture. Rotate with Acibenzolar-S-methyl for resistance management.",
        "prevention_tips": "Use certified disease-free seeds. Avoid working in wet fields. Rotate crops every 2–3 years.",
    },
    "Pepper,_bell___healthy": {
        "organic_treatment": "No treatment needed. Maintain with compost tea foliar spray.",
        "chemical_treatment": "No treatment required. Preventive copper spray during wet conditions.",
        "prevention_tips": "Stake plants to avoid soil contact. Ensure good drainage. Monitor for early signs.",
    },
    "Potato___Early_blight": {
        "organic_treatment": "Apply neem oil (2%) or copper hydroxide spray every 7 days. Remove infected lower leaves.",
        "chemical_treatment": "Spray Mancozeb (0.25%) or Chlorothalonil at first sign. Repeat every 7–10 days.",
        "prevention_tips": "Use certified disease-free seed potatoes. Maintain proper plant nutrition. Avoid overhead irrigation.",
    },
    "Potato___Late_blight": {
        "organic_treatment": "Apply Copper oxychloride (0.3%) spray immediately. Remove and destroy all infected plant material.",
        "chemical_treatment": "Spray Metalaxyl + Mancozeb (Ridomil Gold) every 7 days during humid conditions.",
        "prevention_tips": "Plant resistant varieties. Monitor weather forecasts for blight conditions. Hill up soil around plants.",
    },
    "Potato___healthy": {
        "organic_treatment": "No treatment needed. Apply balanced compost and potassium-rich fertilizer.",
        "chemical_treatment": "No treatment required. Preventive program during humid weather.",
        "prevention_tips": "Hill regularly. Avoid overhead irrigation. Harvest in dry conditions.",
    },
    "Raspberry___healthy": {
        "organic_treatment": "No treatment needed. Mulch with wood chips. Apply compost annually.",
        "chemical_treatment": "No treatment required. Dormant oil spray as preventive.",
        "prevention_tips": "Prune old canes after fruiting. Provide good air circulation. Avoid waterlogged soil.",
    },
    "Soybean___healthy": {
        "organic_treatment": "No treatment needed. Inoculate with Bradyrhizobium if not previously grown.",
        "chemical_treatment": "No treatment required. Scout regularly for early pest/disease detection.",
        "prevention_tips": "Rotate with cereals. Avoid compaction. Monitor for soybean rust during humid conditions.",
    },
    "Squash___Powdery_mildew": {
        "organic_treatment": "Spray potassium bicarbonate (1 tbsp/L) or diluted neem oil every 5–7 days.",
        "chemical_treatment": "Apply Sulfur (0.2%) or Myclobutanil at first sign. Do not apply sulfur when temperatures exceed 35°C.",
        "prevention_tips": "Plant resistant varieties. Ensure good air circulation. Avoid excess nitrogen fertilization.",
    },
    "Strawberry___Leaf_scorch": {
        "organic_treatment": "Remove infected leaves. Apply neem oil spray every 7 days. Mulch around plants.",
        "chemical_treatment": "Spray Captan or Copper fungicide at early infection. Repeat every 10–14 days.",
        "prevention_tips": "Plant certified disease-free runners. Renovate beds after harvest. Avoid overhead irrigation.",
    },
    "Strawberry___healthy": {
        "organic_treatment": "No treatment needed. Apply compost and straw mulch.",
        "chemical_treatment": "No treatment required. Preventive copper spray during wet periods.",
        "prevention_tips": "Renovate beds annually. Ensure good drainage. Remove old leaves after harvest.",
    },
    "Tomato___Bacterial_spot": {
        "organic_treatment": "Copper hydroxide spray (1.5g/L) every 5 days. Remove and destroy infected leaves.",
        "chemical_treatment": "Apply fixed copper + Mancozeb at 7-day intervals. Rotate bactericides to prevent resistance.",
        "prevention_tips": "Use certified disease-free seeds. Treat seeds with hot water (50°C, 25 min) before planting. Avoid overhead irrigation.",
    },
    "Tomato___Early_blight": {
        "organic_treatment": "Spray neem oil + copper soap mixture every 7 days. Remove lower infected leaves.",
        "chemical_treatment": "Apply Mancozeb (0.25%) or Chlorothalonil every 7–10 days. Start at first sign.",
        "prevention_tips": "Stake plants. Mulch to prevent soil splash. Rotate crops. Maintain plant nutrition.",
    },
    "Tomato___Late_blight": {
        "organic_treatment": "Immediately remove and destroy all infected tissue. Spray Bordeaux mixture (1%).",
        "chemical_treatment": "Apply Metalaxyl + Mancozeb every 5–7 days. Use Cymoxanil in severe cases.",
        "prevention_tips": "Monitor weather for cool, wet conditions. Plant resistant varieties. Avoid overhead watering.",
    },
    "Tomato___Leaf_Mold": {
        "organic_treatment": "Improve ventilation in greenhouse. Spray copper-based fungicide every 7 days.",
        "chemical_treatment": "Apply Chlorothalonil or Difenoconazole at 7-day intervals. Ensure good coverage.",
        "prevention_tips": "Maintain relative humidity below 85%. Provide good air circulation. Water at base of plants.",
    },
    "Tomato___Septoria_leaf_spot": {
        "organic_treatment": "Remove infected leaves. Apply copper hydroxide spray every 7 days.",
        "chemical_treatment": "Spray Mancozeb or Chlorothalonil at 7–10 day intervals when disease is present.",
        "prevention_tips": "Stake plants. Mulch well. Avoid wetting foliage. Rotate crops every 2 years.",
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "organic_treatment": "Spray neem oil (2%) or insecticidal soap solution every 5 days. Release predatory mites.",
        "chemical_treatment": "Apply Abamectin or Spiromesifen miticide. Rotate modes of action to prevent resistance.",
        "prevention_tips": "Avoid excessive nitrogen. Manage dust on plants. Maintain adequate soil moisture.",
    },
    "Tomato___Target_Spot": {
        "organic_treatment": "Remove and destroy infected leaves. Apply copper-based fungicide spray.",
        "chemical_treatment": "Spray Azoxystrobin or Pyraclostrobin at 7-day intervals at first disease appearance.",
        "prevention_tips": "Stake plants for air circulation. Avoid leaf wetness. Practice crop rotation.",
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "organic_treatment": "No cure. Remove and destroy infected plants. Control whitefly vector with yellow sticky traps.",
        "chemical_treatment": "Control Bemisia tabaci whitefly with Imidacloprid or Thiamethoxam systemic insecticides.",
        "prevention_tips": "Use virus-resistant varieties. Plant in insect-proof nets. Remove infected plants immediately.",
    },
    "Tomato___Tomato_mosaic_virus": {
        "organic_treatment": "No cure. Remove infected plants. Disinfect tools with 70% alcohol or 1% bleach solution.",
        "chemical_treatment": "No chemical treatment effective against virus. Control with hygiene and crop management.",
        "prevention_tips": "Use resistant varieties. Sanitize tools. Avoid smoking near plants (Tobacco mosaic related). Use certified seed.",
    },
    "Tomato___healthy": {
        "organic_treatment": "No treatment needed. Apply compost tea foliar spray for plant immunity.",
        "chemical_treatment": "No treatment required. Continue preventive spray program.",
        "prevention_tips": "Stake properly. Water at base. Monitor weekly for early signs of pests or disease.",
    },
}


def format_disease_name(raw_name: str, lang: str = "en") -> str:
    """Convert PlantVillage class name to a human-readable disease name in target language."""
    # Disease Name Translations
    TRANSLATIONS = {
        "ta": {
            "Apple": "ஆப்பிள்", "Tomato": "தக்காளி", "Potato": "உருளைக்கிழங்கு", "Corn": "சோளம்",
            "Grape": "திராட்சை", "Orange": "ஆரஞ்சு", "Peach": "பீச்", "healthy": "ஆரோக்கியமானது",
            "Early blight": "ஆரம்பகால கருகல்", "Late blight": "தாமதமான கருகல்",
            "Bacterial spot": "பாக்டீரியா புள்ளி", "Leaf Mold": "இலை அச்சு",
            "Yellow Leaf Curl Virus": "மஞ்சள் இலை சுருள் வைரஸ்", "Scab": "சொறி",
            "Background": "பின்புலம் — தாவரம் கண்டறியப்படவில்லை"
        },
        "hi": {
            "Apple": "सेब", "Tomato": "टमाटर", "Potato": "आलू", "Corn": "मक्का",
            "Grape": "अंगूर", "Orange": "संतरा", "Peach": "आड़ू", "healthy": "स्वस्थ",
            "Early blight": "अगेती झुलसा", "Late blight": "पछैती झुलसा",
            "Bacterial spot": "बैक्टीरिया धब्बा", "Leaf Mold": "लीफ मोल्ड",
            "Yellow Leaf Curl Virus": "येलो लीफ कर्ल वायरस", "Scab": "स्कैब",
            "Background": "पृष्ठभूमि — कोई पौधा नहीं मिला"
        }
    }
    
    if raw_name == "Background_without_leaves":
        return TRANSLATIONS.get(lang, {}).get("Background", "Background — No Plant Detected")
        
    parts = raw_name.split("___")
    plant_raw = parts[0].replace("_", " ").replace(",", "").split(" ")[0] # Simplification
    disease_raw = parts[1].replace("_", " ") if len(parts) > 1 else "Unknown"
    
    t = TRANSLATIONS.get(lang, {})
    plant = t.get(plant_raw, plant_raw)
    
    if disease_raw.lower() == "healthy":
        disease = t.get("healthy", "Healthy")
    else:
        disease = t.get(disease_raw, disease_raw)
        
    if lang == "ta": return f"{plant} - {disease}"
    if lang == "hi": return f"{plant} - {disease}"
    return f"{plant}: {disease}"


def get_treatment(disease_class: str, lang: str = "en") -> Dict[str, str]:
    """Get treatment information in target language."""
    # Simplified localized treatment templates
    TEMPLATES = {
        "ta": {
            "no_leaf": "தாவர இலை எதுவும் கண்டறியப்படவில்லை. அறிகுறிகள் தெளிவாகத் தெரியும் வகையில் ஒரு இலையின் தெளிவான புகைப்படத்தைப் பதிவேற்றவும்.",
            "low_conf": "படம் தெளிவாக இல்லை அல்லது நம்பிக்கை குறைவாக உள்ளது. தயவுசெய்து சிறந்த வெளிச்சத்துடன் மீண்டும் முயற்சிக்கவும்.",
            "organic_fallback": "இயற்கை சிகிச்சை முறைகளுக்கு உங்கள் உள்ளூர் வேளாண்மை அலுவலகத்தை அணுகவும்.",
            "chemical_fallback": "பரிந்துரைக்கப்பட்ட பூஞ்சைக் கொல்லி/பாக்டீரியாக் கொல்லியைப் பயன்படுத்தவும். ஒரு நிபுணரை அணுகவும்.",
            "prevent_fallback": "பயிர் சுழற்சியைப் பயிற்சி செய்யுங்கள் மற்றும் சரியான இடைவெளியைப் பராமரிக்கவும்."
        },
        "hi": {
            "no_leaf": "छवि में किसी पौधे की पत्ती का पता नहीं चला। कृपया लक्षणों वाली एक पत्ती की स्पष्ट फोटो अपलोड करें।",
            "low_conf": "छवि अस्पष्ट है या आत्मविश्वास बहुत कम है। कृपया बेहतर रोशनी के साथ फिर से प्रयास करें।",
            "organic_fallback": "जैविक उपचार विकल्पों के लिए अपने स्थानीय कृषि विस्तार कार्यालय से परामर्श करें।",
            "chemical_fallback": "निदान के आधार पर उचित कवकनाशी/जीवाणुनाशी लागू करें। एक विशेषज्ञ से संपर्क करें।",
            "prevent_fallback": "फसल चक्र अपनाएं और पौधों के बीच उचित दूरी बनाए रखें।"
        }
    }

    treatment = TREATMENT_DB.get(disease_class)
    if not treatment:
        t = TEMPLATES.get(lang, TEMPLATES.get("en", {}))
        return {
            "organic_treatment": t.get("organic_fallback", "Consult local office."),
            "chemical_treatment": t.get("chemical_fallback", "Apply appropriate medicine."),
            "prevention_tips": t.get("prevent_fallback", "Rotate crops.")
        }
    
    # For now, if we don't have full DB translation, we just return the English one or use a translation layer
    # In a real app, you'd have a full TREATMENT_DB_TA, etc.
    return treatment


# Model input size — determined from the saved model's input_shape
MODEL_INPUT_SIZE = 160


def preprocess_image(image_bytes: bytes) -> "np.ndarray":
    """
    Preprocess an image for CNN inference.
    - Opens image from bytes
    - Converts to RGB
    - Resizes to MODEL_INPUT_SIZE x MODEL_INPUT_SIZE (160x160)
    - Normalizes pixel values to 0-1
    - Returns ndarray of shape (1, 160, 160, 3)
    """
    img = Image.open(BytesIO(image_bytes)).convert("RGB")
    img = img.resize((MODEL_INPUT_SIZE, MODEL_INPUT_SIZE))
    arr = np.array(img) / 255.0
    return np.expand_dims(arr, axis=0).astype(np.float32)


def predict_disease(model, tensor: "np.ndarray", lang: str = "en") -> Dict[str, Any]:
    raw_scores = model.predict(tensor, verbose=0)[0]
    
    # Convert sigmoid scores to softmax probabilities
    scores = np.clip(raw_scores, 1e-7, 1.0 - 1e-7)
    logits = np.log(scores / (1.0 - scores))
    exp_logits = np.exp(logits - np.max(logits))
    softmax_probs = exp_logits / np.sum(exp_logits)

    actual_num_classes = len(softmax_probs)
    class_list = DISEASE_CLASSES[:actual_num_classes]

    top_indices = np.argsort(softmax_probs)[::-1][:3]
    best_idx = int(top_indices[0])
    max_score = float(softmax_probs[best_idx])
    best_class = class_list[best_idx] if best_idx < len(class_list) else "Unknown"

    raw_max_score = float(raw_scores[best_idx])
    
    TEMPLATES = {
        "ta": {
            "no_leaf": "தாவர இலை எதுவும் கண்டறியப்படவில்லை. அறிகுறிகள் தெளிவாகத் தெரியும் வகையில் ஒரு இலையின் தெளிவான புகைப்படத்தைப் பதிவேற்றவும்.",
            "low_conf": "படம் தெளிவாக இல்லை அல்லது நம்பிக்கை குறைவாக உள்ளது. தயவுசெய்து சிறந்த வெளிச்சத்துடன் மீண்டும் முயற்சிக்கவும்."
        },
        "hi": {
            "no_leaf": "छवि में किसी पौधे की पत्ती का पता नहीं चला। कृपया स्पष्ट फोटो अपलोड करें।",
            "low_conf": "छवि अस्पष्ट है या आत्मविश्वास बहुत कम है। कृपया फिर से प्रयास करें।"
        }
    }
    t = TEMPLATES.get(lang, {"no_leaf": "No leaf detected.", "low_conf": "Unclear image."})

    if raw_max_score < 0.40 or best_class == "Background_without_leaves":
        msg = t["low_conf"]
        if best_class == "Background_without_leaves":
            msg = t["no_leaf"]
            
        return {
            "status": "inconclusive",
            "message": msg,
            "confidence": round(max_score * 100, 2),
        }

    top_3 = []
    for idx in top_indices:
        i = int(idx)
        class_name = class_list[i] if i < len(class_list) else "Unknown"
        if class_name == "Background_without_leaves": continue
        top_3.append({
            "disease": format_disease_name(class_name, lang),
            "confidence": round(float(softmax_probs[idx]) * 100, 2),
        })

    treatment = get_treatment(best_class, lang)

    return {
        "status": "success",
        "disease": format_disease_name(best_class, lang),
        "confidence": round(max_score * 100, 2),
        "top_3": top_3,
        "treatment": treatment,
    }
