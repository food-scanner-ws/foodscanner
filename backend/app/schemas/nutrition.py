from pydantic import BaseModel
from typing import List, Optional
from datetime import date


class MealItemResponse(BaseModel):
    id: int
    food_name: str
    quantity_g: float
    calories: float
    protein: float
    carbs: float
    fat: float
    confidence: Optional[float] = None
    is_estimate: bool = False

    class Config:
        from_attributes = True


class MealResponse(BaseModel):
    id: int
    meal_type: str
    date: date
    notes: Optional[str] = None
    items: List[MealItemResponse] = []
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


class DailyNutrition(BaseModel):
    date: date
    total_calories: float
    total_protein: float
    total_carbs: float
    total_fat: float
    meals: List[MealResponse] = []
    calorie_target: float = 2500
    protein_target: float = 120


class WeeklyNutrition(BaseModel):
    start_date: date
    end_date: date
    daily_data: List[dict] = []
    total_calories: float = 0
    total_protein: float = 0
    avg_calories: float = 0
    avg_protein: float = 0
    days_tracked: int = 0
    meals_logged: int = 0
    calorie_target: float = 2500
    protein_target: float = 120


class MonthlyNutrition(BaseModel):
    month: int
    year: int
    average_calories: float
    average_protein: float
    days_tracked: int
