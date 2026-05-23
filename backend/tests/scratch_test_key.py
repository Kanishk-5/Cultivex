import google.generativeai as genai
from app.core.config import settings

if not settings.GEMINI_API_KEY:
    print("MISSING_KEY")
else:
    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        models = [m.name for m in genai.list_models()]
        print(f"SUCCESS: {models}")
    except Exception as e:
        print(f"ERROR: {e}")
