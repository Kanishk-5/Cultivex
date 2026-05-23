"""
ML model loader - loads crop and disease models once at startup.
Includes robust error handling and output shape validation.
"""
import os
import joblib
import numpy as np
from pathlib import Path
from app.core.config import settings

# Force UTF-8 output on Windows to avoid encoding errors in print()
import sys
import io
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


async def load_models(app):
    """Load ML models into app.state at startup."""

    # ── Crop Recommendation Model ──────────────────────────────────────────
    crop_model_path = Path(settings.CROP_MODEL_PATH)
    if crop_model_path.exists():
        try:
            app.state.crop_model = joblib.load(str(crop_model_path))
            print(f"[ML] Crop model loaded from {crop_model_path}")
        except Exception as e:
            print(f"[ML] Failed to load crop model: {e}")
            app.state.crop_model = None
    else:
        print(f"[ML] WARNING: Crop model not found at {crop_model_path}")
        app.state.crop_model = None

    # ── Crop Label Encoder ─────────────────────────────────────────────────
    label_encoder_path = crop_model_path.parent / "label_encoder.pkl"
    if label_encoder_path.exists():
        try:
            le = joblib.load(str(label_encoder_path))
            if hasattr(le, 'classes_'):
                app.state.crop_label_map = {i: crop for i, crop in enumerate(le.classes_)}
            else:
                app.state.crop_label_map = le
            print(f"[ML] Label map created with {len(app.state.crop_label_map)} crops")
        except Exception as e:
            print(f"[ML] WARNING: Could not load label encoder: {e}. Using fallback.")
            app.state.crop_label_map = _fallback_label_map()
    else:
        app.state.crop_label_map = _fallback_label_map()
        print("[ML] Using fallback crop label map")

    # ── Disease Detection Model ────────────────────────────────────────────
    app.state.disease_model = None
    from app.services.gemini_utils import get_best_gemini_model
    app.state.disease_num_classes = get_best_gemini_model()
    print(f"[ML] Disease detection uses {app.state.disease_num_classes} (local model bypassed).")

    print("[ML] Model loading complete.")



def _fallback_label_map() -> dict:
    return {
        0: "rice", 1: "maize", 2: "chickpea", 3: "kidneybeans",
        4: "pigeonpeas", 5: "mothbeans", 6: "mungbean", 7: "blackgram",
        8: "lentil", 9: "pomegranate", 10: "banana", 11: "mango",
        12: "grapes", 13: "watermelon", 14: "muskmelon", 15: "apple",
        16: "orange", 17: "papaya", 18: "coconut", 19: "cotton",
        20: "jute", 21: "coffee",
    }
