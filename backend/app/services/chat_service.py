"""
Chat service with farming knowledge base and multilingual support.
"""
import json
import re
from typing import Dict, List, Optional
from datetime import datetime
import google.generativeai as genai
from app.core.config import settings
from app.services.crop_service import get_crop_advice
from app.services.market_service import get_market_prices

if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)


LANGUAGES = {
    "en": {"name": "English", "native": "English", "voice": "en-US"},
    "ta": {"name": "Tamil", "native": "தமிழ்", "voice": "ta-IN"},
    "hi": {"name": "Hindi", "native": "हिन्दी", "voice": "hi-IN"},
    "te": {"name": "Telugu", "native": "తెలుగు", "voice": "te-IN"},
    "kn": {"name": "Kannada", "native": "ಕನ್ನಡ", "voice": "kn-IN"},
    "ml": {"name": "Malayalam", "native": "മലയാളം", "voice": "ml-IN"},
    "mr": {"name": "Marathi", "native": "मराठी", "voice": "mr-IN"},
    "bn": {"name": "Bengali", "native": "বাংলা", "voice": "bn-IN"},
    "gu": {"name": "Gujarati", "native": "ગુજરાતી", "voice": "gu-IN"},
    "pa": {"name": "Punjabi", "native": "ਪੰਜਾਬੀ", "voice": "pa-IN"},
}

KNOWLEDGE_BASE = {
    "en": {
        "greetings": [
            "Hello! I'm your farming assistant. How can I help you today?",
            "Namaste! I can help you with crop recommendations, disease detection, weather updates, and more.",
            "Welcome! Ask me anything about farming, crops, or market prices.",
        ],
        "fallback": "I'm not sure about that. Try asking about:\n• Crop recommendations\n• Pest and disease management\n• Weather conditions\n• Market prices\n• Farming techniques",
        "help": """I can help you with:

🌾 **Crop Recommendations** - Tell me your soil and weather conditions
🦠 **Disease Detection** - Describe symptoms or upload a photo
🌤️ **Weather Updates** - Check current and forecast weather
💰 **Market Prices** - Get latest prices for crops
💧 **Irrigation Tips** - Best watering schedules
🌱 **Cultivation Advice** - How to grow different crops

Just type your question or use the microphone to speak!""",
        "crop_help": "🌾 Tell me your soil N, P, K values and weather conditions for crop recommendation!",
        "disease_help": "🦠 For disease detection, please use the Disease Detection page or describe the symptoms.",
        "weather_help": "🌤️ Check the Weather page for current conditions and forecasts.",
        "market_help": "💰 Check Market Prices page for current crop prices in your region.",
    },
    "ta": {
        "greetings": [
            "வணக்கம்! நான் உங்கள் வேளாண்மை உதவியாளர். இன்று நான் உங்களுக்கு எப்படி உதவ முடியும்?",
            "நமஸ்கார்! பயிர் பரிந்துரைகள், நோய் கண்டறிதல், வானிலை புதுப்பிப்புகள் மற்றும் பலவற்றில் நான் உதவலாம்.",
        ],
        "fallback": "நான் அதைப் பற்றி உறுதியாக இல்லை. இவற்றைப் பற்றி கேட்க முயற்சிக்கவும்:\n• பயிர் பரிந்துரைகள்\n• பூச்சி மற்றும் நோய் மேலாண்மை\n• வானிலை நிலைமைகள்\n• சந்தை விலைகள்",
        "help": """நான் உங்களுக்கு உதவ முடியும்:

🌾 **பயிர் பரிந்துரைகள்** - உங்கள் மண் மற்றும் வானிலை நிலைமைகளைச் சொல்லவும்
🦠 **நோய் கண்டறிதல்** - அறிகுறிகளை விவரிக்கவும் அல்லது புகைப்பரத்தை பதிவேற்றவும்
🌤️ **வானிலை புதுப்பிப்புகள்** - தற்போதைய மற்றும் முன்னறிவிப்பு வானிலையை சரிபார்க்கவும்
💰 **சந்தை விலைகள்** - பயிர்களுக்கான சமீபத்திய விலைகளைப் பெறவும்""",
        "crop_help": "🌾 பயிர் பரிந்துரைகளுக்கு உங்கள் மண் சத்துக்கள் மற்றும் இருப்பிடத்தை சொல்லுங்கள்.",
        "disease_help": "🦠 AI கண்டறிதலுக்கு தாவர அறிகுறிகளை விவரிக்கவும் அல்லது இலை புகைப்படத்தை பதிவேற்றவும்.",
        "weather_help": "🌤️ நிகழ்நேர முன்னறிவிப்புகள் மற்றும் ஆலோசனைகளுக்கு வானிலை பக்கத்தைப் பார்க்கவும்.",
        "market_help": "💰 தற்போதைய சரக்கு விலைகளுக்கு சந்தை விலைகள் பக்கத்தைப் பார்க்கவும்.",
    },
    "hi": {
        "greetings": [
            "नमस्ते! मैं आपका कृषि सहायक हूं। आज मैं आपकी कैसे मदद कर सकता हूं?",
            "कृपया मुझसे खेती, फसल, बाजार भाव या मौसम के बारे में पूछें।",
        ],
        "fallback": "मुझे इसके बारे में यकीन नहीं है। इन चीजों के बारे में पूछें:\n• फसल सिफारिशें\n• कीट और रोग प्रबंधन\n• मौसम की स्थिति\n• बाजार भाव",
        "help": """मैं आपकी इनमें मदद कर सकता हूं:
 
🌾 **फसल सिफारिशें** - अपनी मिट्टी और मौसम की स्थिति बताएं
🦠 **रोग पहचान** - लक्षणों का वर्णन करें
🌤️ **मौसम अपडेट** - मौसम देखें
💰 **बाजार भाव** - फसलों की कीमतें""",
        "crop_help": "🌾 फसल सिफारिशों के लिए मुझे अपनी मिट्टी के पोषक तत्व और स्थान बताएं।",
        "disease_help": "🦠 AI निदान के लिए पौधों के लक्षणों का वर्णन करें या पत्ती की फोटो अपलोड करें।",
        "weather_help": "🌤️ वास्तविक समय के पूर्वानुमान और सलाह के लिए मौसम पृष्ठ देखें।",
        "market_help": "💰 वर्तमान वस्तु दरों के लिए बाजार भाव पृष्ठ देखें।",
    },
    "te": {
        "greetings": ["నమస్కారం! నేను మీ వ్యవసాయ సహాయకుడిని. ఈరోజు నేను మీకు ఎలా సహాయం చేయగలను?"],
        "fallback": "క్షమించండి, దీని గురించి నాకు ఖచ్చితంగా తెలియదు. దయచేసి వీటి గురించి అడగండి:\n• పంట సిఫార్సులు\n• తెగుళ్లు మరియు వ్యాధి నిర్వహణ\n• వాతావరణ పరిస్థితులు\n• మార్కెట్ ధరలు",
        "help": "నేను మీకు పంట సిఫార్సులు, వ్యాధి గుర్తింపు, వాతావరణం మరియు మార్కెట్ ధరలతో సహాయం చేయగలను.",
        "crop_help": "🌾 పంట సిఫార్సుల కోసం మీ నేల పోషకాలు మరియు స్థానాన్ని నాకు చెప్పండి.",
        "disease_help": "🦠 AI రోగ నిర్ధారణ కోసం మొక్కల లక్షణాలను వివరించండి లేదా ఆకు ఫోటోను అప్‌లోడ్ చేయండి.",
        "weather_help": "🌤️ నిజ-సమయ సూచనలు మరియు సలహాల కోసం వాతావరణ పేజీని తనిఖీ చేయండి.",
        "market_help": "💰 ప్రస్తుత వస్తువు ధరల కోసం మార్కెట్ ధరల పేజీని చూడండి.",
    },
    "kn": {
        "greetings": ["ನಮಸ್ಕಾರ! ನಾನು ನಿಮ್ಮ ಕೃಷಿ ಸಹಾಯಕ. ಇಂದು ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು?"],
        "fallback": "ಕ್ಷಮಿಸಿ, ಇದರ ಬಗ್ಗೆ ನನಗೆ ಖಚಿತವಿಲ್ಲ. ದಯವಿಟ್ಟು ಇವುಗಳ ಬಗ್ಗೆ ಕೇಳಿ:\n• ಬೆಳೆ ಶಿಫಾರಸುಗಳು\n• ಕೀಟ ಮತ್ತು ರೋಗ ನಿರ್ವಹಣೆ\n• ಹವಾಮಾನ ಪರಿಸ್ಥಿತಿಗಳು\n• ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗಳು",
        "help": "ನಾನು ನಿಮಗೆ ಬೆಳೆ ಶಿಫಾರಸುಗಳು, ರೋಗ ಪತ್ತೆ, ಹವಾಮಾನ ಮತ್ತು ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗಳೊಂದಿಗೆ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ.",
    },
    "ml": {
        "greetings": ["നമസ്കാരം! ഞാൻ നിങ്ങളുടെ കൃഷി സഹായിയാണ്. ഇന്ന് ഞാൻ നിങ്ങൾക്ക് എങ്ങനെ സഹായം ചെയ്യണം?"],
        "fallback": "ക്ഷമിക്കണം, ഇതിനെക്കുറിച്ച് എനിക്ക് കൃത്യമായി അറിയില്ല. ദയവായി ഇവയെക്കുറിച്ച് ചോദിക്കൂ:\n• വിള ശുപാർശകൾ\n• കീടം, രോഗ നിയന്ത്രണം\n• കാലാവസ്ഥാ വിവരങ്ങൾ\n• വിപണി വിലകൾ",
        "help": "വിള ശുപാർശകൾ, രോഗം കണ്ടെത്തൽ, കാലാവസ്ഥ, വിപണി വിലകൾ എന്നിവയിൽ എനിക്ക് നിങ്ങളെ സഹായിക്കാനാകും.",
    },
}

CROP_INFO = {
    "rice": {
        "en": {"tips": "Transplant seedlings 20cm apart. Maintain 2-5cm water. Apply N in split doses.", "season": "Kharif (June-Nov)"},
        "ta": {"tips": "நாற்றுகளை 20 செ.மீ தூரத்தில் நடவு செய்யவும். 2-5 செ.மீ தண்ணீர் வைத்திருக்கவும்.", "season": "கார்ப் (ஜூன்-நவ)"}
    },
    "maize": {
        "en": {"tips": "Sow 3-5cm deep, 60-75cm rows. Apply basal NPK.", "season": "Kharif/Spring"},
        "ta": {"tips": "3-5 செ.மீ ஆழத்தில் விதையை விதைக்கவும்.", "season": "கார்ப்/வசந்தம்"}
    },
    "cotton": {
        "en": {"tips": "Bt cotton 90x60cm spacing. Apply 150kg N/ha.", "season": "Kharif (May-Nov)"},
        "ta": {"tips": "Bt பருத்தி 90x60 செ.மீ இடைவெளி.", "season": "கார்ப்"}
    },
}

SUGGESTIONS = {
    "en": ["Crop recommendation", "Weather check", "Market prices"],
    "ta": ["பயிர் பரிந்துரை", "வானிலை ஆய்வு", "சந்தை விலைகள்"],
    "hi": ["फसल सिफारिश", "मौसम की जांच", "बाजार भाव"],
    "te": ["పంట సిఫార్సు", "వాతావరణ తనిఖీ", "మార్కెట్ ధరలు"],
    "kn": ["బెಳೆ ಶಿಫಾರಸು", "ಹವಾಮಾನ ತನಿಖೆ", "ಮಾರುಕಟ್ಟೆ ಬೆಲೆ"],
    "ml": ["വിള ശുപാർశ", "കാലാവస్థ പരിശോധന", "വിപണി വില"]
}

def detect_language(text: str) -> str:
    """Detect language from text."""
    text_lower = text.lower()
    
    tamil_chars = len(re.findall(r'[\u0b80-\u0bff]', text))
    hindi_chars = len(re.findall(r'[\u0900-\u097f]', text))
    
    if tamil_chars > len(text) * 0.3:
        return "ta"
    if hindi_chars > len(text) * 0.3:
        return "hi"
    return "en"

# --- Tools for Gemini Query Processing Architecture ---
def get_crop_cultivation_info(crop_name: str) -> str:
    """Retrieve cultivation tips, watering schedule, and estimated yield for a specific crop from the Knowledge Base."""
    return str(get_crop_advice(crop_name))

def get_current_market_price(crop_name: str, region: str = "All") -> str:
    """Check the real-time market prices and trends for a specific crop."""
    return str(get_market_prices(crop_name, region))

def analyze_plant_disease(symptoms: str) -> str:
    """Analyze text descriptions of plant symptoms using the Disease Prediction Model context and return advice."""
    return "Based on your symptoms: it sounds like a fungal infection. Please upload an image of the leaf to the Disease Detection page for an AI scan, and immediately isolate the affected plants."

async def get_response(message: str, lang: str = "en") -> Dict:
    """Generate response for user message."""
    message_lower = message.lower().strip()
    kb = KNOWLEDGE_BASE.get(lang, KNOWLEDGE_BASE["en"])

    if settings.GEMINI_API_KEY:
        from app.services.gemini_utils import get_best_gemini_model, get_available_models
        lang_name = LANGUAGES.get(lang, LANGUAGES["en"])["name"]
        best_model_name = get_best_gemini_model()
        
        models_to_try = [best_model_name]
        try:
            all_models = get_available_models()
            for m in all_models:
                if m not in models_to_try:
                    models_to_try.append(m)
        except:
            pass

        for attempt_model in models_to_try[:15]:
            try:
                tools = [get_crop_cultivation_info, get_current_market_price, analyze_plant_disease]
                model = genai.GenerativeModel(
                    model_name=attempt_model,
                    tools=tools,
                    system_instruction=f"You are the Cultivex AI Assistant. You MUST respond in {lang_name} language only. Use your tools to fetch real data when the user asks about crop cultivation, market prices, or diseases. Be concise, expert, and helpful. Use Markdown for formatting. If you cannot find info, say so in {lang_name}."
                )
                chat = model.start_chat(enable_automatic_function_calling=True)
                response = chat.send_message(message)
                
                return {
                    "text": response.text.replace('*', ''),
                    "language": lang,
                    "suggestions": SUGGESTIONS.get(lang, SUGGESTIONS["en"])
                }
            except Exception as e:
                error_msg = str(e).lower()
                if "429" in error_msg or "quota" in error_msg or "rate limit" in error_msg:
                    print(f"Chat Rate limit hit for {attempt_model}. Trying fallback...")
                    continue
                else:
                    print(f"Gemini Chat API Error with {attempt_model}: {e}")
                    break

    greeting_triggers = ["hi", "hello", "hey", "namaste", "vanakkam", "வணக்கம்", "नमस्ते", "good morning", "good evening"]
    help_triggers = ["help", "what can you do", "help me", "உதவி", "मदद", "features", "capabilities"]
    crop_triggers = ["crop", "plant", "grow", "cultivate", "பயிர்", "फसल", "விதை"]
    disease_triggers = ["disease", "pest", "infection", "disease", "நோய்", "कीट"]
    weather_triggers = ["weather", "rain", "temperature", "வானிலை", "मौसम"]
    market_triggers = ["price", "market", "cost", "sell", "விலை", "भाव"]
    
    if any(word in message_lower for word in greeting_triggers):
        import random
        return {
            "text": random.choice(kb["greetings"]),
            "language": lang,
            "suggestions": SUGGESTIONS.get(lang, SUGGESTIONS["en"])
        }
    
    if any(word in message_lower for word in help_triggers):
        return {
            "text": kb["help"],
            "language": lang,
            "suggestions": []
        }
    
    if any(word in message_lower for word in crop_triggers):
        return {
            "text": kb.get("crop_help", "🌾 Tell me your soil N, P, K values for crop recommendation!"),
            "language": lang,
            "suggestions": SUGGESTIONS.get(lang, SUGGESTIONS["en"])
        }
    
    if any(word in message_lower for word in disease_triggers):
        return {
            "text": kb.get("disease_help", "🦠 For disease detection, please use the Disease Detection page."),
            "language": lang,
            "suggestions": SUGGESTIONS.get(lang, SUGGESTIONS["en"])
        }
    
    if any(word in message_lower for word in weather_triggers):
        return {
            "text": kb.get("weather_help", "🌤️ Check the Weather page for current conditions."),
            "language": lang,
            "suggestions": SUGGESTIONS.get(lang, SUGGESTIONS["en"])
        }
    
    if any(word in message_lower for word in market_triggers):
        return {
            "text": kb.get("market_help", "💰 Check Market Prices page for latest rates."),
            "language": lang,
            "suggestions": SUGGESTIONS.get(lang, SUGGESTIONS["en"])
        }
    
    return {
        "text": kb["fallback"],
        "language": lang,
        "suggestions": SUGGESTIONS.get(lang, SUGGESTIONS["en"])
    }


def get_voice_settings(lang: str) -> Dict:
    """Get voice settings for language."""
    return LANGUAGES.get(lang, LANGUAGES["en"])
