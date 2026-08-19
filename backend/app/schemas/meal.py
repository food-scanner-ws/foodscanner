from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime
from app.models.meal import MealType


class MealItemCreate(BaseModel):
    food_id: Optional[int] = None
    food_name: str
    quantity_g: float
    quantity_display: Optional[str] = None
    quantity_unit: Optional[str] = "g"
    calories: float
    protein: float
    carbs: Optional[float] = 0
    fat: Optional[float] = 0
    confidence: Optional[float] = None
    is_estimate: bool = False


class MealItemResponse(BaseModel):
    id: int
    meal_id: int
    food_name: str
    quantity_g: float
    calories: float
    protein: float
    carbs: float
    fat: float
    confidence: Optional[float] = None
    is_estimate: bool = False
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MealCreate(BaseModel):
    meal_type: MealType
    date: date
    notes: Optional[str] = None
    items: List[MealItemCreate]


class MealUpdate(BaseModel):
    meal_type: Optional[MealType] = None
    date: Optional[date] = None
    notes: Optional[str] = None


class MealResponse(BaseModel):
    id: int
    user_id: int
    meal_type: str
    date: date
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    items: List[MealItemResponse] = []

    class Config:
        from_attributes = True
