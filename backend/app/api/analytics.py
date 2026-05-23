"""
Analytics API routes: aggregated data for charts and dashboards.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.db.models import CropPredictionHistory, DiseasePredictionHistory, User
from app.core.security import get_current_user

router = APIRouter()


@router.get("/dashboard-stats")
async def dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Get summary stats for the dashboard header cards."""
    # Total crop predictions for this user
    crop_count = await db.execute(
        select(func.count(CropPredictionHistory.id))
        .where(CropPredictionHistory.user_id == current_user.id)
    )
    total_predictions = crop_count.scalar() or 0

    # Unique crops recommended
    unique_crops = await db.execute(
        select(func.count(func.distinct(CropPredictionHistory.recommended_crop)))
        .where(CropPredictionHistory.user_id == current_user.id)
    )
    crops_tracked = unique_crops.scalar() or 0

    # Disease detections
    disease_count = await db.execute(
        select(func.count(DiseasePredictionHistory.id))
        .where(DiseasePredictionHistory.user_id == current_user.id)
    )
    diseases_detected = disease_count.scalar() or 0

    return {
        "total_predictions": total_predictions,
        "crops_tracked": crops_tracked,
        "diseases_detected": diseases_detected,
        "alerts_this_week": 2,  # Can be made dynamic with weather alerts
    }


@router.get("/crop-distribution")
async def crop_distribution(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Get crop recommendation frequency distribution for bar chart."""
    result = await db.execute(
        select(
            CropPredictionHistory.recommended_crop,
            func.count(CropPredictionHistory.id).label("count"),
        )
        .where(CropPredictionHistory.user_id == current_user.id)
        .group_by(CropPredictionHistory.recommended_crop)
        .order_by(func.count(CropPredictionHistory.id).desc())
        .limit(10)
    )
    rows = result.all()
    return [{"crop": r.recommended_crop, "count": r.count} for r in rows]


@router.get("/disease-distribution")
async def disease_distribution(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Get disease detection frequency distribution for pie chart."""
    result = await db.execute(
        select(
            DiseasePredictionHistory.disease_detected,
            func.count(DiseasePredictionHistory.id).label("count"),
        )
        .where(DiseasePredictionHistory.user_id == current_user.id)
        .group_by(DiseasePredictionHistory.disease_detected)
        .order_by(func.count(DiseasePredictionHistory.id).desc())
        .limit(8)
    )
    rows = result.all()
    return [{"disease": r.disease_detected, "count": r.count} for r in rows]
