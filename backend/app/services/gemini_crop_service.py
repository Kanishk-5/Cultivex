import json
import google.generativeai as genai
from app.core.config import settings
from app.services.gemini_utils import get_best_gemini_model

def recommend_crop_with_gemini(data) -> dict:
    """
    Use Google Gemini API to recommend crops based on soil and weather data.
    """
    if not settings.GEMINI_API_KEY:
        raise Exception("GEMINI_API_KEY is not set.")

    prompt = f"""
    You are an expert agricultural scientist. 
    Analyze these soil and climate parameters to recommend the best crop:
    - Nitrogen (N): {data.N}
    - Phosphorus (P): {data.P}
    - Potassium (K): {data.K}
    - Temperature: {data.temperature}°C
    - Humidity: {data.humidity}%
    - pH: {data.ph}
    - Rainfall: {data.rainfall}mm

    Return strictly a JSON object with this structure:
    {{
        "recommended_crop": "Crop Name",
        "confidence": 98.5,
        "top_3": [
            {{"crop": "Crop Name", "confidence": 98.5, "rank": 1}},
            {{"crop": "Secondary Crop", "confidence": 1.0, "rank": 2}},
            {{"crop": "Tertiary Crop", "confidence": 0.5, "rank": 3}}
        ],
        "cultivation_tips": "Practical tips for growing this crop in these conditions",
        "watering_schedule": "Detailed irrigation advice",
        "estimated_yield": "Expected yield per hectare",
        "best_season": "Optimal planting and harvesting months"
    }}
    """

    from app.services.gemini_utils import get_best_gemini_model, get_available_models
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
            print(f"Attempting crop recommendation with model: {attempt_model}")
            model = genai.GenerativeModel(attempt_model, generation_config={"response_mime_type": "application/json"})
            response = model.generate_content(prompt)
            result_text = response.text.strip()
            
            # Clean up markdown if present
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            return json.loads(result_text.strip())
        except Exception as e:
            error_msg = str(e).lower()
            if "429" in error_msg or "quota" in error_msg or "rate limit" in error_msg:
                print(f"Crop Rate limit hit for {attempt_model}. Trying fallback...")
                continue
            else:
                print(f"Gemini Crop API error with {attempt_model}: {e}")
                break

    return {
        "recommended_crop": "Inconclusive",
        "confidence": 0.0,
        "top_3": [],
        "cultivation_tips": "AI analysis unavailable due to rate limits. Please try again later.",
        "watering_schedule": "N/A",
        "estimated_yield": "N/A",
        "best_season": "N/A"
    }
