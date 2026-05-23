"""
Pydantic schemas for crop recommendation endpoints.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class CropInput(BaseModel):
    """Input parameters for crop recommendation."""
    N: float = Field(..., description="Nitrogen ratio in soil (kg/ha)")
    P: float = Field(..., description="Phosphorous ratio in soil (kg/ha)")
    K: float = Field(..., description="Potassium ratio in soil (kg/ha)")
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., description="Relative humidity percentage")
    ph: float = Field(..., description="Soil pH value")
    rainfall: float = Field(..., description="Rainfall in millimeters")
    lang: str = Field("en", description="Language for advice (en, ta, hi, te)")


class CropPrediction(BaseModel):
    """A single crop prediction with confidence."""
    rank: int
    crop: str
    confidence: float
    confidence_level: str
    why_selected: str


class CropRecommendationResponse(BaseModel):
    """Full response for crop recommendation."""
    recommended_crop: str
    confidence: float
    confidence_level: str
    confidence_message: str
    top_3: List[CropPrediction]
    cultivation_tips: str
    watering_schedule: str
    estimated_yield: str
    best_season: str
    input_quality: str
