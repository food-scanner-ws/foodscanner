from pydantic import BaseModel
from typing import Optional
from app.models.profile import ActivityLevel, Goal
from datetime import datetime


class ProfileSetup(BaseModel):
    """Sent during onboarding after registration."""
    body_weight_kg: float
    height_cm: float
    age: int
    activity_level: ActivityLevel
    goal: Goal


class ProfileUpdate(BaseModel):
    """For updating individual fields later."""
    daily_calorie_target: Optional[int] = None
    daily_protein_target: Optional[int] = None
    body_weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    age: Optional[int] = None
    activity_level: Optional[ActivityLevel] = None
    goal: Optional[Goal] = None


class ProfileResponse(BaseModel):
    id: int
    user_id: int
    daily_calorie_target: int
    daily_protein_target: int
    body_weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    age: Optional[int] = None
    activity_level: Optional[str] = None
    goal: Optional[str] = None
    bmr: Optional[int] = None
    tdee: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
