import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, confusion_matrix
import joblib
import os

try:
    from xgboost import XGBClassifier
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False
    print("XGBoost not available, skipping XGB model.")

# 1. Generate Synthetic Data
crop_data = {
    'apple': [20,134,199,22,92,5.9,112],
    'banana': [100,82,50,27,80,6.0,104],
    'blackgram': [40,67,19,29,65,7.0,67],
    'chickpea': [40,67,80,17,16,7.4,79],
    'coconut': [21,16,30,27,94,5.8,175],
    'coffee': [101,28,30,25,58,6.5,158],
    'cotton': [120,40,20,24,82,6.5,80],
    'grapes': [23,132,200,24,82,6.0,69],
    'jute': [80,40,40,25,80,6.5,175],
    'kidneybeans': [20,67,20,20,21,5.7,105],
    'lentil': [18,68,19,24,64,6.9,45],
    'maize': [80,48,50,22,65,6.5,60],
    'mango': [20,27,30,31,50,6.0,94],
    'mothbeans': [21,48,20,28,54,7.0,51],
    'mungbean': [20,40,20,28,85,6.5,48],
    'muskmelon': [100,17,50,29,92,6.5,25],
    'orange': [20,16,10,22,92,7.0,110],
    'papaya': [50,59,50,34,92,6.5,143],
    'pigeonpeas': [20,67,20,28,49,6.0,149],
    'pomegranate': [18,18,41,22,90,6.0,107],
    'rice': [90,42,43,21,82,6.5,203],
    'watermelon': [99,59,50,25,85,6.5,51]
}

print("Generating synthetic data (2200 rows)...")
rows = []
for crop, centers in crop_data.items():
    for _ in range(100):
        # Add ±10% gaussian noise (std dev = 5% of value to stay within ±10% mostly)
        noisy_values = [v + np.random.normal(0, v * 0.05) for v in centers]
        rows.append(noisy_values + [crop])

df = pd.DataFrame(rows, columns=['N','P','K','temperature','humidity','ph','rainfall','label'])

# 2. Encoding labels
le = LabelEncoder()
# Fit alphabetically as requested
le.fit(sorted(crop_data.keys()))
df['label_encoded'] = le.transform(df['label'])

X = df.drop(['label', 'label_encoded'], axis=1)
y = df['label_encoded']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

models = {}

# a) RandomForest Calibrated
print("\nTraining RandomForest (Calibrated)...")
rf = RandomForestClassifier(n_estimators=500, max_depth=None, random_state=42)
calibrated_rf = CalibratedClassifierCV(rf, cv=5, method='isotonic')
calibrated_rf.fit(X_train, y_train)
models['RandomForest_Calibrated'] = calibrated_rf

# b) GradientBoosting
print("Training GradientBoosting...")
gb = GradientBoostingClassifier(n_estimators=200, learning_rate=0.1, max_depth=5, random_state=42)
gb.fit(X_train, y_train)
models['GradientBoosting'] = gb

# c) XGBoost
if XGB_AVAILABLE:
    print("Training XGBoost...")
    xgb = XGBClassifier(n_estimators=300, max_depth=6, learning_rate=0.1, eval_metric='mlogloss', random_state=42)
    xgb.fit(X_train, y_train)
    models['XGBoost'] = xgb

# 3. Evaluate and Compare
results = []
for name, model in models.items():
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    avg_conf = np.mean(np.max(y_prob, axis=1))
    
    print(f"\n--- {name} ---")
    print(f"Accuracy: {acc:.4f}")
    print(f"Avg Max Prob: {avg_conf:.4f}")
    
    # Specific confusion matrix for maize and watermelon
    maize_idx = le.transform(['maize'])[0]
    wm_idx = le.transform(['watermelon'])[0]
    
    cm = confusion_matrix(y_test, y_pred)
    print(f"Maize (class {maize_idx}) Correct: {cm[maize_idx, maize_idx]}/{np.sum(cm[maize_idx, :])}")
    print(f"Watermelon (class {wm_idx}) Correct: {cm[wm_idx, wm_idx]}/{np.sum(cm[wm_idx, :])}")
    
    results.append({'name': name, 'accuracy': acc, 'avg_conf': avg_conf, 'model': model})

# 4. Pick best model and save
# Criteria: highest avg confidence + accuracy
best_result = max(results, key=lambda x: x['accuracy'] + x['avg_conf'])
print(f"\nBEST MODEL: {best_result['name']}")

best_model = best_result['model']

# If the best model isn't already calibrated, calibrate it for the final pipeline
# (Though the user asked for RF to be calibrated specifically, let's ensure the final is calibrated)
final_classifier = best_model
if not isinstance(best_model, CalibratedClassifierCV):
    print(f"Calibrating {best_result['name']} for final pipeline...")
    final_classifier = CalibratedClassifierCV(best_model, cv=5, method='isotonic')
    final_classifier.fit(X_train, y_train)

pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('classifier', final_classifier)
])
# Need to refit pipeline on whole training set or just use trained final_classifier
# Standard practice: refit entire pipeline
pipeline.fit(X_train, y_train)

save_path = 'd:/Crop project/backend/app/models/crop_recommendation_pipeline_v2.pkl'
joblib.dump(pipeline, save_path)
joblib.dump(le, 'd:/Crop project/backend/app/models/label_encoder.pkl')
print(f"Saved pipeline to {save_path}")

# 5. Final Validation
print("\n--- FINAL VALIDATION ---")
success_count = 0
for crop, ideal in crop_data.items():
    input_data = pd.DataFrame([ideal], columns=['N','P','K','temperature','humidity','ph','rainfall'])
    pred_idx = pipeline.predict(input_data)[0]
    probs = pipeline.predict_proba(input_data)[0]
    pred_crop = le.inverse_transform([pred_idx])[0]
    conf = probs[pred_idx] * 100
    
    status = "PASS" if pred_crop == crop else "FAIL"
    if status == "PASS": success_count += 1
    print(f"Crop: {crop:<12} | Predicted: {pred_crop:<12} | Confidence: {conf:5.1f}% | {status}")

print(f"\nValidation Score: {success_count}/22")
