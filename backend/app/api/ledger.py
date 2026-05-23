"""
Farm Ledger API routes: income/expense tracking.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from app.db.database import get_db
from app.db.models import FarmLedger
from app.schemas.user import LedgerEntry, LedgerEntryResponse
from app.core.security import get_current_user
from typing import Optional

router = APIRouter()


@router.post("", status_code=201)
async def add_ledger_entry(
    data: LedgerEntry,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Add a new income or expense entry to the farm ledger."""
    entry_date = date.fromisoformat(data.entry_date)
    entry = FarmLedger(
        user_id=current_user.id,
        entry_type=data.entry_type,
        amount=data.amount,
        crop=data.crop,
        description=data.description,
        entry_date=entry_date,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return {
        "id": entry.id,
        "entry_type": entry.entry_type,
        "amount": entry.amount,
        "crop": entry.crop,
        "description": entry.description,
        "entry_date": entry.entry_date.isoformat(),
        "created_at": entry.created_at.isoformat(),
    }


@router.get("")
async def get_ledger(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    limit: int = Query(50, ge=1, le=200),
    entry_type: Optional[str] = Query(None),
    crop: Optional[str] = Query(None),
):
    """Get all ledger entries for the current user."""
    query = select(FarmLedger).where(FarmLedger.user_id == current_user.id)
    if entry_type:
        query = query.where(FarmLedger.entry_type == entry_type)
    if crop:
        query = query.where(FarmLedger.crop == crop)
    query = query.order_by(desc(FarmLedger.entry_date)).limit(limit)

    result = await db.execute(query)
    entries = result.scalars().all()

    return [
        {
            "id": e.id,
            "entry_type": e.entry_type,
            "amount": e.amount,
            "crop": e.crop,
            "description": e.description,
            "entry_date": e.entry_date.isoformat(),
            "created_at": e.created_at.isoformat(),
        }
        for e in entries
    ]


@router.get("/summary")
async def get_ledger_summary(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Get income/expense summary totals for the current user."""
    result = await db.execute(
        select(
            FarmLedger.entry_type,
            func.sum(FarmLedger.amount).label("total"),
            func.count(FarmLedger.id).label("count"),
        )
        .where(FarmLedger.user_id == current_user.id)
        .group_by(FarmLedger.entry_type)
    )
    rows = result.all()

    summary = {"income": 0, "expense": 0, "income_count": 0, "expense_count": 0}
    for row in rows:
        summary[row.entry_type] = round(float(row.total), 2)
        summary[f"{row.entry_type}_count"] = row.count

    summary["net_profit"] = round(summary["income"] - summary["expense"], 2)
    return summary


@router.delete("/{entry_id}")
async def delete_ledger_entry(
    entry_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Delete a ledger entry (only if owned by the current user)."""
    result = await db.execute(
        select(FarmLedger).where(
            FarmLedger.id == entry_id,
            FarmLedger.user_id == current_user.id,
        )
    )
    entry = result.scalar_one_or_none()
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")

    await db.delete(entry)
    await db.commit()
    return {"detail": "Entry deleted successfully"}
