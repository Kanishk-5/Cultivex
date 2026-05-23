"""
Weather API routes - public endpoint (no auth required).
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any
from app.services.weather_service import fetch_weather, search_location

router = APIRouter()


@router.get("")
async def get_weather(
    lat: float = Query(..., ge=-90, le=90, description="Latitude"),
    lon: float = Query(..., ge=-180, le=180, description="Longitude"),
    lang: str = Query("en", description="Language code")
):
    """
    Get current weather and 7-day forecast for the given coordinates.
    Public endpoint — no authentication required.
    Returns farming advice based on forecast conditions.
    """
    try:
        data = await fetch_weather(lat, lon, lang)
        return data
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Weather API error: {str(e)}")


@router.get("/search")
async def find_location(
    q: str = Query(..., min_length=2, description="City name or location query"),
):
    """Search for location coordinates by city name."""
    try:
        return await search_location(q)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Geocoding error: {str(e)}")
