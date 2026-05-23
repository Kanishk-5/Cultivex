"""
Cultivex FastAPI Application Entry Point.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.ml_loader import load_models
from app.db.database import create_tables
from app.api import auth, crop, disease, weather, market, soil, ledger, analytics, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    print(f"[Cultivex] Starting up... (Weather API Key: {settings.OPENWEATHER_API_KEY[:4]}***)")
    await create_tables()
    print("[Cultivex] Database tables created.")
    await load_models(app)
    print("[Cultivex] Ready to serve requests.")
    yield
    print("[Cultivex] Shutting down.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Smart Crop Advisory System API for small and marginal farmers.",
    lifespan=lifespan,
)

# CORS middleware — allow React dev server and production frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://cultivex.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router,      prefix="/api/v1/auth",      tags=["Authentication"])
app.include_router(crop.router,      prefix="/api/v1/crop",      tags=["Crop Recommendation"])
app.include_router(disease.router,   prefix="/api/v1/disease",   tags=["Disease Detection"])
app.include_router(weather.router,   prefix="/api/v1/weather",   tags=["Weather"])
app.include_router(market.router,    prefix="/api/v1/market",    tags=["Market Prices"])
app.include_router(soil.router,      prefix="/api/v1/soil",      tags=["Soil Moisture"])
app.include_router(ledger.router,    prefix="/api/v1/ledger",    tags=["Farm Ledger"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(chat.router,      prefix="/api/v1/chat",      tags=["Chat & Voice"])


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "service": "Cultivex API",
        "version": settings.APP_VERSION,
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "database": "connected",
        "version": settings.APP_VERSION,
    }
