from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class FoodBase(BaseModel):
    name: str
    category: Optional[str] = None
    serving_unit: str
    grams_per_unit: float
    calories_per_100g: float
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float
    is_custom: bool = False

class FoodCreate(FoodBase):
    pass

class FoodResponse(FoodBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
