"""
Cultivex application configuration.
Loads settings from environment variables / .env file.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./cultivex.db"

    # Security
    SECRET_KEY: str = "cultivex-dev-secret-key-change-in-production-min32"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # External APIs
    OPENWEATHER_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL_NAME: str = ""
    MARKET_API_KEY: str = ""

    # ML Model Paths
    CROP_MODEL_PATH: str = "app/models/crop_recommendation_pipeline_v2.pkl"
    DISEASE_MODEL_PATH: str = "app/models/plant_disease_recog_model_pwp.keras"

    # Application
    APP_NAME: str = "Cultivex API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
