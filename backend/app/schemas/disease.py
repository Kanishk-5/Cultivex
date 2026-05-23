"""
Pydantic schemas for disease detection endpoints.
"""
from pydantic import BaseModel
from typing import List, Optional


class DiseasePrediction(BaseModel):
    """A single disease prediction."""
    disease: str
    confidence: float


class TreatmentInfo(BaseModel):
    """Treatment information for a detected disease."""
    organic_treatment: str
    chemical_treatment: str
    prevention_tips: str


class DiseaseDetectionResponse(BaseModel):
    """Full response for disease detection."""
    status: str
    disease: Optional[str] = None
    confidence: Optional[float] = None
    top_3: Optional[List[DiseasePrediction]] = None
    treatment: Optional[TreatmentInfo] = None
    message: Optional[str] = None
