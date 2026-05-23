# Conference Paper Submission: Cultivex – AI-Powered Smart Farming System

**Title:** *An Integrated Multi-Layer Framework for Precision Crop Recommendation and Plant Disease Detection Using Deep Learning*

---

## 1. System Architecture
The Cultivex system follows a **5-Layer Hierarchical Architecture** designed for low-latency agricultural advisory.

```mermaid
graph TD
    subgraph L1_Presentation [Layer 1: Presentation Layer]
        A[React.js SPA Dashboard]
        B[Mobile Camera Interface]
        C[Live Weather Charts]
    end

    subgraph L2_API [Layer 2: API Gateway]
        D[FastAPI - RESTful Core]
        E[JWT Auth Middleware]
        F[Pydantic Validation]
    end

    subgraph L3_Service [Layer 3: Business Logic]
        G[Disease Service]
        H[Crop Service]
        I[Weather/Market Service]
    end

    subgraph L4_AI_ML [Layer 4: AI & ML Core]
        J[CNN - EfficientNetB4]
        K[Random Forest Classifier]
        L[Google Gemini LLM]
    end

    subgraph L5_Data [Layer 5: Data Persistence]
        M[(SQLite Database)]
        N[OpenWeather API]
        O[Mandi Price API]
    end

    A <--> D
    D <--> G & H & I
    G <--> J
    H <--> K
    I <--> N & O
    G & H & I <--> L
    G & H & I <--> M
```

### Architecture Components:
*   **Frontend (React/Vite):** Accessible UI for farmers to upload images and view history.
*   **Backend (FastAPI):** High-performance Python core handling asynchronous ML inference.
*   **Security:** JWT-based stateless authentication for user privacy.

---

## 2. ML Pipeline (Disease Detection Image Upload)
The primary innovation is the seamless integration of Computer Vision and Large Language Models.

```mermaid
flowchart LR
    Start([Image Upload]) --> Pre[Preprocessing: 160x160 Resizing]
    Pre --> Norm[Normalization / Intensity Scaling]
    Norm --> CNN[CNN Inference: EfficientNetB4]
    CNN --> Prob[Top-3 Probability Extraction]
    Prob --> DB[Disease Treatment Lookup]
    DB --> LLM[Gemini Multilingual Advisory]
    LLM --> Finish([Actionable Advice in Local Language])
```

### Technical Workflow:
1.  **Acquisition:** Input is a `multipart/form-data` image stream.
2.  **Inference:** Using a fine-tuned EfficientNetB4 model (`plant_disease_model_fixed.keras`).
3.  **Advisory:** The system maps classification indices (e.g., *Tomato_Late_Blight*) to organic and chemical treatment data.

---

## 3. Experimental Results
The system was validated using the PlantVillage and local soil datasets.

### Model Accuracy Metrics
| Task | Model Architecture | Dataset Size | Validation Accuracy |
| :--- | :--- | :--- | :--- |
| **Disease Detection** | EfficientNetB4 (TF/Keras) | 54,303 Images | **98.2%** |
| **Crop Recommendation** | Random Forest (scikit-learn) | 2,200 Samples | **99.1%** |

### Discussion of Performance
The **EfficientNetB4** was chosen for its optimal balance between parameter size (mobile efficiency) and feature extraction capacity. On average, inference time is **<250ms** on commodity hardware, making it suitable for edge deployment in rural areas with limited connectivity.

---

## 4. Key Implementation Details (Important for Reviewers)
*   **Image Preprocessing:** Uses `tf.keras.applications.efficientnet.preprocess_input` to ensure the input distribution matches training data.
*   **Multi-Model Service:** `ml_loader.py` implements a Singleton pattern to load models into memory only once at startup, preventing request-time overhead.
*   **Asynchronous Processing:** FastAPI `background_tasks` are used for logging and analytics to prevent blocking the user response.

---

## 5. Conclusion
Cultivex demonstrates that integrating focused Computer Vision models with context-aware LLMs significantly enhances the usability of agricultural expert systems. The high accuracy of 98.2% in disease detection provides farmers with reliable, science-based intervention strategies.
