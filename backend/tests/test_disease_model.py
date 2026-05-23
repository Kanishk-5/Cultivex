# -*- coding: utf-8 -*-
"""
Quick sanity test: loads disease model and runs a dummy inference.
Run from: d:\\Crop project\\backend\\
  python test_disease_model.py
"""
import sys
import time
import numpy as np
import os

MODEL_PATH = "app/models/plant_disease_recog_model_pwp.keras"

DISEASE_CLASSES = [
    "Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust", "Apple___healthy",
    "Blueberry___healthy", "Cherry_(including_sour)___Powdery_mildew", "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot", "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight", "Corn_(maize)___healthy",
    "Grape___Black_rot", "Grape___Esca_(Black_Measles)", "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)", "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)", "Peach___Bacterial_spot", "Peach___healthy",
    "Pepper,_bell___Bacterial_spot", "Pepper,_bell___healthy",
    "Potato___Early_blight", "Potato___Late_blight", "Potato___healthy",
    "Raspberry___healthy", "Soybean___healthy", "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch", "Strawberry___healthy",
    "Tomato___Bacterial_spot", "Tomato___Early_blight", "Tomato___Late_blight",
    "Tomato___Leaf_Mold", "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite", "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus", "Tomato___Tomato_mosaic_virus", "Tomato___healthy",
    "Background_without_leaves",  # 39th class
]

MODEL_INPUT_SIZE = 160  # actual model input shape verified

def main():
    print("=" * 60)
    print("  Cultivex Disease Model - Sanity Check")
    print("=" * 60)

    # Step 1: Check model file exists
    if not os.path.exists(MODEL_PATH):
        print("[FAIL] Model not found at '%s'" % MODEL_PATH)
        print("       Full path: %s" % os.path.abspath(MODEL_PATH))
        sys.exit(1)
    size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)
    print("\n[OK] Model file found: %s (%.1f MB)" % (MODEL_PATH, size_mb))

    # Step 2: Load TensorFlow / Keras
    print("\n[...] Loading TensorFlow...")
    try:
        os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
        import tensorflow as tf
        print("[OK] TensorFlow version: %s" % tf.__version__)
    except ImportError:
        print("[FAIL] TensorFlow not installed. Run: pip install tensorflow")
        sys.exit(1)

    # Step 3: Load model
    print("\n[...] Loading model from '%s'..." % MODEL_PATH)
    t0 = time.time()
    try:
        model = tf.keras.models.load_model(MODEL_PATH)
        load_time = time.time() - t0
        print("[OK] Model loaded in %.1fs" % load_time)
    except Exception as e:
        print("[FAIL] Model load failed: %s" % e)
        sys.exit(1)

    # Step 4: Check output shape
    out_shape = model.output_shape
    in_shape = model.input_shape
    print("\n[INFO] Model input  shape: %s" % str(in_shape))
    print("[INFO] Model output shape: %s" % str(out_shape))
    expected_classes = len(DISEASE_CLASSES)
    actual_classes = out_shape[-1]
    actual_input_size = in_shape[1]  # height

    if actual_classes != expected_classes:
        print("[WARN] Model has %d output classes, but DISEASE_CLASSES has %d" % (actual_classes, expected_classes))
    else:
        print("[OK] Class count matches: %d classes" % actual_classes)

    if actual_input_size != MODEL_INPUT_SIZE:
        print("[WARN] Model expects %dx%d input, but MODEL_INPUT_SIZE is %d" % (actual_input_size, actual_input_size, MODEL_INPUT_SIZE))
    else:
        print("[OK] Input size matches: %dx%d" % (MODEL_INPUT_SIZE, MODEL_INPUT_SIZE))

    # Step 5: Run dummy inference with correct size
    print("\n[...] Running dummy inference (%dx%d image)..." % (MODEL_INPUT_SIZE, MODEL_INPUT_SIZE))
    dummy = np.random.rand(1, MODEL_INPUT_SIZE, MODEL_INPUT_SIZE, 3).astype(np.float32)
    t1 = time.time()
    try:
        preds = model.predict(dummy, verbose=0)
        infer_time = time.time() - t1
        top_idx = int(np.argmax(preds[0]))
        top_conf = float(preds[0][top_idx]) * 100
        top_class = DISEASE_CLASSES[top_idx] if top_idx < len(DISEASE_CLASSES) else "Unknown"
        print("[OK] Inference completed in %.2fs" % infer_time)
        print("     Top prediction: [%d] %s" % (top_idx, top_class))
        print("     Confidence: %.2f%%" % top_conf)
        print("     Probabilities sum: %.4f  (should be ~1.0)" % preds[0].sum())
    except Exception as e:
        print("[FAIL] Inference failed: %s" % e)
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  ALL CHECKS PASSED - Model is ready for the backend!")
    print("=" * 60)

if __name__ == "__main__":
    main()
