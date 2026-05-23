"""
SQLAlchemy ORM models for Cultivex database.
"""
import uuid
from datetime import datetime, date
from sqlalchemy import (
    Column, String, Float, Boolean, DateTime, Date,
    Text, ForeignKey, JSON, CheckConstraint
)
from sqlalchemy.orm import relationship
from app.db.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class User(Base):
    """User account model."""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=True)
    phone = Column(String(20), unique=True, nullable=False)
    location = Column(String(255), nullable=True)
    farm_size_acres = Column(Float, nullable=True)
    hashed_password = Column(String(255), nullable=False)
    preferred_language = Column(String(10), default="en")
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    # Relationships
    crop_predictions = relationship("CropPredictionHistory", back_populates="user", cascade="all, delete-orphan")
    disease_predictions = relationship("DiseasePredictionHistory", back_populates="user", cascade="all, delete-orphan")
    ledger_entries = relationship("FarmLedger", back_populates="user", cascade="all, delete-orphan")


class CropPredictionHistory(Base):
    """History of crop recommendation predictions."""
    __tablename__ = "crop_predictions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    N = Column(Float, nullable=False)
    P = Column(Float, nullable=False)
    K = Column(Float, nullable=False)
    temperature = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    ph = Column(Float, nullable=False)
    rainfall = Column(Float, nullable=False)
    recommended_crop = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)
    top_3_results = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="crop_predictions")


class DiseasePredictionHistory(Base):
    """History of disease detection predictions."""
    __tablename__ = "disease_predictions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    image_url = Column(String(500), nullable=True)
    disease_detected = Column(String(100), nullable=False)
    confidence = Column(Float, nullable=False)
    top_3_results = Column(JSON, nullable=True)
    treatment_given = Column(JSON, nullable=True)
    crop_type = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="disease_predictions")


class FarmLedger(Base):
    """Farm income/expense ledger entries."""
    __tablename__ = "farm_ledger"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    entry_type = Column(String(10), nullable=False)
    amount = Column(Float, nullable=False)
    crop = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    entry_date = Column(Date, nullable=False, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        CheckConstraint("entry_type IN ('income', 'expense')", name="check_entry_type"),
    )

    # Relationships
    user = relationship("User", back_populates="ledger_entries")
