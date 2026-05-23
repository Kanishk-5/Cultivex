# Cultivex - Smart Farming System 🌱

Cultivex is an advanced, full-stack Smart Farming assistant designed to empower farmers with machine learning-driven agricultural insights. The system combines real-time data integration, local machine learning models, and advanced generative AI to provide highly accurate crop recommendations, real-time weather analytics, live crop market price feeds, and plant disease diagnosis.

---

## 🚀 Key Features

*   **Crop Recommendation:** Predicts the most suitable crop based on soil conditions (N, P, K, pH) and environmental parameters (temperature, humidity, rainfall) using a robust scikit-learn ML pipeline.
*   **Plant Disease Diagnosis:** Classifies 38 distinct crop diseases using an EfficientNet/MobileNet-based Convolutional Neural Network (CNN) model, with fallback to Google's Gemini Vision API.
*   **Live Weather Integration:** Fetches hyper-local, real-time weather data and forecasts from the OpenWeather API.
*   **Market Price Feed:** Delivers live tracking of agricultural commodity and crop prices.
*   **Modern Web Dashboard:** A responsive, interactive user interface built with React, Vite, and beautiful modern CSS.
*   **Unified Startup:** Run both the FastAPI backend and React frontend concurrently using a single command.

---

## 📂 Project Structure

The project has been organized according to professional software development standards, isolating machine learning workflows, documentation, and the application layers:

```text
cultivex/
├── backend/                  # FastAPI Application
│   ├── app/                  # Main Application Package
│   │   ├── api/              # API Route Handlers (endpoints)
│   │   ├── core/             # App Config, Security, and ML Model Loader
│   │   ├── db/               # Database Connection & Models
│   │   ├── models/           # Trained ML Pickle/Keras Models & DB Tables
│   │   ├── schemas/          # Pydantic Schemas (data validation)
│   │   └── services/         # Integrations (Gemini API, Weather, Market)
│   ├── tests/                # Local sanity tests & model checks
│   ├── Dockerfile            # Container definition for backend
│   ├── requirements.txt      # Python dependencies
│   └── .env.example          # Sample environment variables
│
├── frontend/                 # React + Vite Application
│   ├── src/                  # React components, pages, and hooks
│   ├── public/               # Static assets
│   ├── vite.config.js        # Vite compilation configuration
│   ├── package.json          # Node dependencies
│   └── .env.example          # Sample client configuration
│
├── notebooks/                # Machine Learning Training Assets
│   ├── resnet.ipynb          # Model training notebook (ResNet)
│   ├── efficientnet.ipynb    # Model training notebook (EfficientNet)
│   ├── mobilenet.ipynb       # Model training notebook (MobileNet)
│   ├── inference.ipynb       # Inference checking notebook
│   ├── wheatDisDet.ipynb     # Wheat disease detection training notebook
│   ├── train_crop_model.py   # Training script for scikit-learn recommendation
│   └── retrain_crop_v2.py    # Retraining script for recommendation v2
│
├── docs/                     # Project Documents & Papers
│   ├── cultivex_architecture.html
│   ├── cultivex_conference_paper.html
│   └── cultivex_conference_paper.md
│
├── docker-compose.yml        # Orchestrates frontend & backend containers
├── package.json              # Unified root package manager
├── start_backend.ps1         # Windows script to spin up backend
├── start_frontend.ps1        # Windows script to spin up frontend
└── .gitignore                # Comprehensive Git tracking exclusions
```

---

## 🛠️ Quick Start & Installation

### 1. Prerequisites
Ensure you have the following installed on your machine:
*   [Node.js](https://nodejs.org/) (v18+)
*   [Python](https://www.python.org/) (v3.10+)

---

### 2. Backend Setup
1.  Navigate to the backend directory:
    ```bash
    cd backend
    ```
2.  Create a virtual environment:
    ```bash
    python -m venv .venv
    ```
3.  Activate the virtual environment:
    *   **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
    *   **Mac/Linux:** `source .venv/bin/activate`
4.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
5.  Set up environment configurations:
    *   Copy `.env.example` to `.env`:
        ```bash
        cp .env.example .env
        ```
    *   Open `.env` and fill in your custom API keys (e.g., `OPENWEATHER_API_KEY`, `GEMINI_API_KEY`, `MARKET_API_KEY`).

---

### 3. Frontend Setup
1.  Navigate to the frontend directory:
    ```bash
    cd ../frontend
    ```
2.  Install dependencies:
    ```bash
    npm install
    ```
3.  Set up client environment configurations:
    *   Copy `.env.example` to `.env`:
        ```bash
        cp .env.example .env
        ```

---

## 🏃 Running the Application

### Option A: Unified Concurrent Run (Recommended)
From the **root directory** of the project, run:
```bash
npm install
npm start
```
This automatically initiates both the backend server (on `http://localhost:8000`) and frontend development server (on `http://localhost:5173`) simultaneously.

### Option B: Manual Startup

*   **FastAPI Backend:**
    Navigate to `backend/` and run:
    ```bash
    uvicorn app.main:app --reload
    ```
    *(Alternatively, on Windows double-click `start_backend.ps1`)*

*   **React Frontend:**
    Navigate to `frontend/` and run:
    ```bash
    npm run dev
    ```
    *(Alternatively, on Windows double-click `start_frontend.ps1`)*

---

## 🔒 Security & Best Practices (Git)

1.  **Do not commit `.env` files:** Local configuration secrets are excluded by the root `.gitignore`. Always distribute templates via `.env.example` files.
2.  **Model Storage:** The ML pipelines are saved in `backend/app/models/`. If these models exceed Git's large file limits in the future, we recommend configuring Git LFS (Large File Storage) or storing them in an external cloud bucket.
3.  **Local Databases:** Local SQLite databases (`backend/cultivex.db`) are excluded by `.gitignore` to prevent corruption and local credential leaking.
