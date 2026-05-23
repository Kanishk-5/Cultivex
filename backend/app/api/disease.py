"""
Disease detection API routes.
POST /api/v1/disease/detect        — authenticated, saves to history
POST /api/v1/disease/detect-public — no auth required, for quick testing
GET  /api/v1/disease/history       — authenticated, returns user history
"""
from fastapi import APIRouter, UploadFile, File, Request, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.db.models import DiseasePredictionHistory
from app.core.security import get_current_user

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/jpg"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB (increased from 5 MB)


from app.services.gemini_disease_service import detect_disease_with_gemini

def _run_detection(request: Request, contents: bytes, crop_type: str = "unknown", lang: str = "en") -> dict:
    """Shared helper: use Gemini Vision API to detect plant disease."""
    from app.services.gemini_disease_service import detect_disease_with_gemini
    return detect_disease_with_gemini(contents, crop_type, lang)


# ── Authenticated endpoint ────────────────────────────────────────────────────

@router.post("/detect")
async def detect_disease(
    image: UploadFile = File(...),
    crop_type: str = "unknown",
    lang: str = "en",
    request: Request = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Detect plant disease from a leaf image (authenticated).
    Accepts JPEG, PNG, or WebP images (max 10 MB).
    Saves result to user history.
    """
    if image.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {image.content_type}. Please upload JPEG, PNG, or WebP.",
        )

    contents = await image.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 10 MB.")

    result = _run_detection(request, contents, crop_type, lang)

    # Save to history (only for successful/inconclusive results)
    disease_name = result.get("disease", "inconclusive")
    confidence = result.get("confidence", 0.0)

    history = DiseasePredictionHistory(
        user_id=current_user.id,
        disease_detected=disease_name,
        confidence=confidence,
        top_3_results=result.get("top_3"),
        treatment_given=result.get("treatment"),
        crop_type=crop_type,
    )
    db.add(history)
    await db.commit()

    return result


# ── Public test endpoint (no auth) ───────────────────────────────────────────

@router.post("/detect-public")
async def detect_disease_public(
    image: UploadFile = File(...),
    lang: str = "en",
    request: Request = None,
):
    """
    Detect plant disease from a leaf image (no authentication required).
    Use this for quick testing without logging in.
    Results are NOT saved to history.
    """
    if image.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {image.content_type}. Please upload JPEG, PNG, or WebP.",
        )

    contents = await image.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 10 MB.")

    return _run_detection(request, contents, lang=lang)


# ── History ───────────────────────────────────────────────────────────────────

@router.get("/history")
async def get_disease_history(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    limit: int = 20,
):
    """Get the user's disease detection history."""
    from sqlalchemy import select, desc
    result = await db.execute(
        select(DiseasePredictionHistory)
        .where(DiseasePredictionHistory.user_id == current_user.id)
        .order_by(desc(DiseasePredictionHistory.created_at))
        .limit(limit)
    )
    records = result.scalars().all()
    return [
        {
            "id": r.id,
            "disease_detected": r.disease_detected,
            "confidence": r.confidence,
            "crop_type": r.crop_type,
            "created_at": r.created_at.isoformat(),
        }
        for r in records
    ]


# ── Model status ──────────────────────────────────────────────────────────────

@router.get("/model-status")
async def model_status(request: Request):
    """Check if the disease detection model is loaded and ready."""
    from app.services.gemini_utils import get_best_gemini_model
    return {
        "model_loaded": True,
        "num_classes": get_best_gemini_model(),
        "status": "ready"
    }
