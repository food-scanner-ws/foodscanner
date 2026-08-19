from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.meal import Meal, MealItem
from app.schemas.meal import MealCreate, MealResponse, MealUpdate, MealItemCreate, MealItemResponse
from app.auth import get_current_user
from typing import List
from datetime import date

router = APIRouter(prefix="/api/meals", tags=["meals"])

@router.post("", response_model=MealResponse)
def create_meal(meal_data: MealCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    meal_dict = meal_data.model_dump(exclude={"items"})
    db_meal = Meal(**meal_dict, user_id=current_user.id)
    db.add(db_meal)
    db.flush() # get id
    
    for item_data in meal_data.items:
        db_item = MealItem(**item_data.model_dump(), meal_id=db_meal.id)
        db.add(db_item)
        
    db.commit()
    db.refresh(db_meal)
    return db_meal

@router.get("/today", response_model=List[MealResponse])
def get_today_meals(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = date.today()
    return db.query(Meal).filter(Meal.user_id == current_user.id, Meal.date == today).all()

@router.get("/history", response_model=List[MealResponse])
def get_meals_history(start_date: date, end_date: date, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Meal).filter(
        Meal.user_id == current_user.id,
        Meal.date >= start_date,
        Meal.date <= end_date
    ).all()

@router.get("/{id}", response_model=MealResponse)
def get_meal(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    meal = db.query(Meal).filter(Meal.id == id, Meal.user_id == current_user.id).first()
    if not meal:
        raise HTTPException(status_code=404, detail="Meal not found")
    return meal

@router.put("/{id}", response_model=MealResponse)
def update_meal(id: int, meal_data: MealUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    meal = db.query(Meal).filter(Meal.id == id, Meal.user_id == current_user.id).first()
    if not meal:
        raise HTTPException(status_code=404, detail="Meal not found")
    
    for key, value in meal_data.model_dump().items():
        setattr(meal, key, value)
    
    db.commit()
    db.refresh(meal)
    return meal

@router.delete("/{id}")
def delete_meal(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    meal = db.query(Meal).filter(Meal.id == id, Meal.user_id == current_user.id).first()
    if not meal:
        raise HTTPException(status_code=404, detail="Meal not found")
    db.delete(meal)
    db.commit()
    return {"detail": "Meal deleted"}

@router.put("/{meal_id}/items/{item_id}", response_model=MealItemResponse)
def update_meal_item(meal_id: int, item_id: int, item_data: MealItemCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    meal = db.query(Meal).filter(Meal.id == meal_id, Meal.user_id == current_user.id).first()
    if not meal:
        raise HTTPException(status_code=404, detail="Meal not found")
        
    item = db.query(MealItem).filter(MealItem.id == item_id, MealItem.meal_id == meal_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
        
    for key, value in item_data.model_dump().items():
        setattr(item, key, value)
        
    db.commit()
    db.refresh(item)
    return item

@router.delete("/{meal_id}/items/{item_id}")
def delete_meal_item(meal_id: int, item_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    meal = db.query(Meal).filter(Meal.id == meal_id, Meal.user_id == current_user.id).first()
    if not meal:
        raise HTTPException(status_code=404, detail="Meal not found")
        
    item = db.query(MealItem).filter(MealItem.id == item_id, MealItem.meal_id == meal_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
        
    db.delete(item)
    db.commit()
    return {"detail": "Item deleted"}
