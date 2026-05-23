import numpy as np

def sigmoid_to_softmax(raw_scores):
    # Clip to avoid division by zero or log of zero
    scores = np.clip(raw_scores, 1e-7, 1.0 - 1e-7)
    
    # Invert sigmoid: log(p / (1 - p))
    logits = np.log(scores / (1.0 - scores))
    
    # Softmax
    exp_logits = np.exp(logits - np.max(logits)) # stability
    softmax_probs = exp_logits / np.sum(exp_logits)
    return softmax_probs

# Simulated raw scores from the user's example
raw_scores = np.zeros(39)
raw_scores[0] = 0.999999  # Corn Northern Leaf Blight
raw_scores[1] = 0.999998  # Grape Black rot
raw_scores[2] = 0.999995  # Corn Cercospora

probs = sigmoid_to_softmax(raw_scores)
print("Softmax probabilities:")
for i in range(3):
    print(f"Class {i}: {probs[i]*100:.2f}%")
