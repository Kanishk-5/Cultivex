import os
import json
import google.generativeai as genai
from app.core.config import settings

# Configure Gemini
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)

def detect_disease_with_gemini(image_bytes: bytes, crop_type: str = "unknown", lang: str = "en") -> dict:
    """
    Use Google Gemini Vision API to detect plant disease from an image.
    Includes a fallback mechanism if the primary model hits a rate limit.
    """
    if not settings.GEMINI_API_KEY:
        raise Exception("GEMINI_API_KEY is not set in the environment.")

    prompt = f"""
    You are an expert agricultural plant pathologist.
    Analyze the provided leaf image to detect any diseases. The user states the crop type is: {crop_type}.
    
    If the image does NOT clearly show a plant leaf, or is too blurry to identify, return:
    {{
        "status": "inconclusive",
        "message": "No clear plant leaf detected or image is too blurry. Please upload a clear photo of a single leaf.",
        "confidence": 0.0
    }}
    
    If you detect a leaf, identify its health status or disease, and return strictly this JSON format:
    {{
        "status": "success",
        "disease": "CropName: DiseaseName" (or "CropName - Healthy" if it is healthy),
        "confidence": 95.5,
        "top_3": [
            {{"disease": "CropName: DiseaseName1", "confidence": 95.5}},
            {{"disease": "CropName: DiseaseName2", "confidence": 3.0}},
            {{"disease": "CropName: DiseaseName3", "confidence": 1.5}}
        ],
        "treatment": {{
            "organic_treatment": "detailed organic treatment instructions",
            "chemical_treatment": "detailed chemical treatment instructions (if applicable, else state 'None recommended')",
            "prevention_tips": "how to prevent this in the future"
        }}
    }}
    
    Return the JSON in the following language: {lang}. 
    Translate all descriptive text, labels, and treatment instructions into {lang}.
    
    Ensure the confidence values sum to roughly 100.
    Return ONLY valid JSON.
    """

    from app.services.gemini_utils import get_best_gemini_model, get_available_models
    
    # Get the best model first
    best_model_name = get_best_gemini_model()
    
    # Models to try (Primary + Fallbacks)
    models_to_try = [best_model_name]
    
    # Add other available models as fallbacks
    try:
        all_models = get_available_models()
        for m in all_models:
            if m not in models_to_try:
                models_to_try.append(m)
    except:
        pass

    # Limit to top 15 attempts to find a model with available quota
    for attempt_model in models_to_try[:15]:
        try:
            print(f"Attempting disease detection with model: {attempt_model}")
            model = genai.GenerativeModel(attempt_model, generation_config={"response_mime_type": "application/json"})
            
            image_parts = [{"mime_type": "image/jpeg", "data": image_bytes}]
            response = model.generate_content([prompt, image_parts[0]])
            
            result_text = response.text.strip()
            
            # Clean up markdown JSON formatting if present
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            result_text = result_text.strip()
            result_data = json.loads(result_text)
            return result_data

        except Exception as e:
            error_msg = str(e).lower()
            # If it's a rate limit error (429) or quota error, try the next model
            if "429" in error_msg or "quota" in error_msg or "rate limit" in error_msg:
                print(f"Rate limit hit for {attempt_model}. Trying next available model...")
                continue
            else:
                print(f"Gemini Vision API error with {attempt_model}: {e}")
                break # Non-quota errors shouldn't be retried with same params usually

    return {
        "status": "inconclusive",
        "message": "AI analysis failed due to rate limits. Please try again in a few minutes.",
        "confidence": 0.0
    }
