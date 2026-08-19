from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.food import Food
from app.schemas.food import FoodCreate, FoodResponse
from typing import List

router = APIRouter(prefix="/api/foods", tags=["foods"])

@router.get("/search", response_model=List[FoodResponse])
def search_foods(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    foods = db.query(Food).filter(Food.name.ilike(f"%{q}%")).all()
    return foods

@router.get("/categories", response_model=List[str])
def list_categories(db: Session = Depends(get_db)):
    categories = db.query(Food.category).distinct().all()
    return [c[0] for c in categories if c[0]]

@router.post("", response_model=FoodResponse)
def create_food(food: FoodCreate, db: Session = Depends(get_db)):
    new_food = Food(**food.model_dump(), is_custom=True)
    db.add(new_food)
    db.commit()
    db.refresh(new_food)
    return new_food
