import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, confusion_matrix
import joblib
import xgboost as xgb

# 1. Generate Synthetic Dataset
ideal_values = {
    'apple': [20, 134, 199, 22, 92, 5.9, 112],
    'banana': [100, 82, 50, 27, 80, 6.0, 104],
    'blackgram': [40, 67, 19, 29, 65, 7.0, 67],
    'chickpea': [40, 67, 80, 17, 16, 7.4, 79],
    'coconut': [21, 16, 30, 27, 94, 5.8, 175],
    'coffee': [101, 28, 30, 25, 58, 6.5, 158],
    'cotton': [120, 40, 20, 24, 82, 6.5, 80],
    'grapes': [23, 132, 200, 24, 82, 6.0, 69],
    'jute': [80, 40, 40, 25, 80, 6.5, 175],
    'kidneybeans': [20, 67, 20, 20, 21, 5.7, 105],
    'lentil': [18, 68, 19, 24, 64, 6.9, 45],
    'maize': [80, 48, 50, 22, 65, 6.5, 60],
    'mango': [20, 27, 30, 31, 50, 6.0, 94],
    'mothbeans': [21, 48, 20, 28, 54, 7.0, 51],
    'mungbean': [20, 40, 20, 28, 85, 6.5, 48],
    'muskmelon': [100, 17, 50, 29, 92, 6.5, 25],
    'orange': [20, 16, 10, 22, 92, 7.0, 110],
    'papaya': [50, 59, 50, 34, 92, 6.5, 143],
    'pigeonpeas': [20, 67, 20, 28, 49, 6.0, 149],
    'pomegranate': [18, 18, 41, 22, 90, 6.0, 107],
    'rice': [90, 42, 43, 21, 82, 6.5, 203],
    'watermelon': [99, 59, 50, 25, 85, 6.5, 51]
}

columns = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
data_rows = []
np.random.seed(42)

for crop, values in ideal_values.items():
    for _ in range(100):
        # Add Â±10% gaussian noise
        noise = np.random.normal(0, 0.1 * np.array(values))
        noisy_values = np.array(values) + noise
        data_rows.append(list(noisy_values) + [crop])

df = pd.DataFrame(data_rows, columns=columns + ['label'])

# Feature Engineering & Splitting
X = df[columns]
y_text = df['label']

le = LabelEncoder()
y = le.fit_transform(y_text)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
print(f"Dataset generated and split. Train shape: {X_train.shape}, Test shape: {X_test.shape}")

# 2. Define Models
models = {
    'RandomForest_Calibrated': Pipeline([
        ('scaler', StandardScaler()),
        ('rf', CalibratedClassifierCV(
            RandomForestClassifier(n_estimators=500, max_depth=None, random_state=42),
            cv=5, method='isotonic'
        ))
    ]),
    'GradientBoosting': Pipeline([
        ('scaler', StandardScaler()),
        ('gbc', GradientBoostingClassifier(n_estimators=200, learning_rate=0.1, max_depth=5, random_state=42))
    ]),
    'XGBoost': Pipeline([
        ('scaler', StandardScaler()),
        ('xgb', xgb.XGBClassifier(
            n_estimators=300, max_depth=6, learning_rate=0.1, 
            use_label_encoder=False, eval_metric='mlogloss', random_state=42
        ))
    ])
}

# 3. Train and Evaluate
results = []
maize_idx = le.transform(['maize'])[0]
watermelon_idx = le.transform(['watermelon'])[0]

print("\n--- Model Evaluation ---")
best_score = -1
best_model_name = ""
best_model = None

for name, model_pipeline in models.items():
    print(f"\nTraining {name}...")
    model_pipeline.fit(X_train, y_train)
    
    y_pred = model_pipeline.predict(X_test)
    y_prob = model_pipeline.predict_proba(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    avg_conf = np.mean(np.max(y_prob, axis=1))
    
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Average Max Probability: {avg_conf:.4f}")
    
    # Specific confusion matrix for maize and watermelon
    cm = confusion_matrix(y_test, y_pred)
    
    print("Confusion Matrix for Maize (True \\ Pred):")
    print(f"True Maize predicted as Maize: {cm[maize_idx, maize_idx]}")
    
    print("Confusion Matrix for Watermelon (True \\ Pred):")
    print(f"True Watermelon predicted as Watermelon: {cm[watermelon_idx, watermelon_idx]}")
    
    
    combined_score = accuracy + avg_conf
    if combined_score > best_score:
        best_score = combined_score
        best_model_name = name
        best_model = model_pipeline

print(f"\n--- Best Model Selection ---")
print(f"Best model based on Accuracy + Avg Confidence: {best_model_name}")

# 4. Save the best model
# Re-wrap in required format: StandardScaler -> best_model -> CalibratedClassifierCV
# If the chosen model is not RF Calibrated, we'll calibrate it to be sure confidence is maximized
if best_model_name != 'RandomForest_Calibrated':
    print(f"\nCalibrating the best model ({best_model_name}) for maximum confidence...")
    # Extract uncalibrated base estimator from pipeline
    base_estimator = best_model.steps[1][1]
    
    final_pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('calibrated', CalibratedClassifierCV(base_estimator, cv=5, method='isotonic'))
    ])
    final_pipeline.fit(X_train, y_train)
    best_model = final_pipeline

model_path = r'd:\Crop project\crop_recommendation_pipeline_v2.pkl'
joblib.dump(best_model, model_path)
print(f"Best model successfully saved to: {model_path}")

# 5. Final Validation
print("\n--- Final Validation Against Ideal Values ---")
valid_df = pd.DataFrame.from_dict(ideal_values, orient='index', columns=columns)

# Predict using the saved best model (for consistency check)
saved_model = joblib.load(model_path)
predictions = saved_model.predict(valid_df)
probabilities = saved_model.predict_proba(valid_df)

predicted_labels = le.inverse_transform(predictions)
max_probs = np.max(probabilities, axis=1)

for expected_crop, pred_crop, prob in zip(ideal_values.keys(), predicted_labels, max_probs):
    status = "PASS" if expected_crop == pred_crop else "FAIL"
    print(f"{expected_crop.capitalize():<15} -> Predicted: {pred_crop:<15} Confidence: {prob*100:>6.2f}% [{status}]")
