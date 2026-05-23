import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
import tensorflow as tf

model_path = "app/models/plant_disease_recog_model_pwp.keras"
model = tf.keras.models.load_model(model_path)

print("Model summary:")
model.summary()

print("\nFirst layer details:")
print(model.layers[0].name)
if hasattr(model.layers[0], 'scale'):
    print("Scale:", model.layers[0].scale)
if hasattr(model.layers[0], 'offset'):
    print("Offset:", model.layers[0].offset)

print("\nChecking if there's a rescaling layer:")
for layer in model.layers[:5]:
    print(layer.name, type(layer))
