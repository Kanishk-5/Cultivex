"""
Crop recommendation API routes.
"""
from fastapi import APIRouter, Request, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.db.models import CropPredictionHistory
from app.schemas.crop import CropInput, CropRecommendationResponse
from app.services.crop_service import predict_crop, get_crop_advice
from app.core.security import get_current_user

router = APIRouter()


@router.post("/recommend", response_model=CropRecommendationResponse)
async def recommend_crop(
    data: CropInput,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Get AI-powered crop recommendation based on soil and weather parameters.
    Requires authentication.
    """
    model = getattr(request.app.state, "crop_model", None)
    label_map = getattr(request.app.state, "crop_label_map", {})

    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Crop recommendation model is not loaded. Please contact administrator.",
        )

    # Run inference
    result = predict_crop(model, label_map, data, lang=data.lang)

    # Save to history
    history = CropPredictionHistory(
        user_id=current_user.id,
        N=data.N,
        P=data.P,
        K=data.K,
        temperature=data.temperature,
        humidity=data.humidity,
        ph=data.ph,
        rainfall=data.rainfall,
        recommended_crop=result["recommended_crop"],
        confidence=result["confidence"],
        top_3_results=result["top_3"],
    )
    db.add(history)
    await db.commit()

    return result


@router.get("/history")
async def get_crop_history(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    limit: int = 20,
):
    """Get the user's crop prediction history."""
    from sqlalchemy import select, desc
    result = await db.execute(
        select(CropPredictionHistory)
        .where(CropPredictionHistory.user_id == current_user.id)
        .order_by(desc(CropPredictionHistory.created_at))
        .limit(limit)
    )
    records = result.scalars().all()
    return [
        {
            "id": r.id,
            "recommended_crop": r.recommended_crop,
            "confidence": r.confidence,
            "N": r.N, "P": r.P, "K": r.K,
            "temperature": r.temperature,
            "humidity": r.humidity,
            "ph": r.ph,
            "rainfall": r.rainfall,
            "created_at": r.created_at.isoformat(),
        }
        for r in records
    ]
