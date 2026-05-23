import google.generativeai as genai
from app.core.config import settings

# Configure Gemini globally if API key is present
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)

_cached_available_models = None
_cached_model_name = None

def get_available_models() -> list:
    """
    Fetch all available Gemini models that support content generation.
    """
    global _cached_available_models
    if _cached_available_models:
        return _cached_available_models

    try:
        models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        _cached_available_models = models
        return models
    except Exception as e:
        print(f"Error fetching Gemini models: {e}")
        return []

def get_best_gemini_model() -> str:
    """
    Dynamically finds the best available Gemini model for the current API key.
    Prioritizes GEMINI_MODEL_NAME from .env if provided and available.
    """
    global _cached_model_name
    if _cached_model_name:
        return _cached_model_name

    available_models = get_available_models()

    # 1. Try to use the model name from environment variables/settings
    if hasattr(settings, 'GEMINI_MODEL_NAME') and settings.GEMINI_MODEL_NAME:
        model_name = settings.GEMINI_MODEL_NAME
        if not model_name.startswith("models/"):
            model_name = f"models/{model_name}"
        
        # Validate if the user-provided model is actually available for this key
        if model_name in available_models:
            _cached_model_name = model_name
            return _cached_model_name
        else:
            print(f"Requested model {model_name} not found in available models. Falling back...")

    # 2. Priority discovery logic
    priorities = [
        "models/gemini-flash-latest",
        "models/gemini-pro-latest",
        "models/gemini-flash-lite-latest",
        "models/gemini-3.1-flash-preview",
        "models/gemini-3-flash-preview",
        "models/gemini-2.5-flash",
        "models/gemini-2.5-pro",
        "models/gemini-2.0-flash",
    ]

    for p in priorities:
        if p in available_models:
            _cached_model_name = p
            return p
    
    # 3. Fallback: find any model with 'flash' or 'pro' in the name
    for m in available_models:
        if "flash" in m or "pro" in m:
            _cached_model_name = m
            return m

    # 4. Absolute fallback
    _cached_model_name = available_models[0] if available_models else "models/gemini-1.5-flash"
    return _cached_model_name
