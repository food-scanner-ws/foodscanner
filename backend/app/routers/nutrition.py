from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.profile import UserProfile
from app.models.meal import Meal, MealItem
from app.schemas.nutrition import DailyNutrition, WeeklyNutrition, MonthlyNutrition
from app.auth import get_current_user
from datetime import date, timedelta
from typing import Optional
import calendar

router = APIRouter(prefix="/api/nutrition", tags=["nutrition"])


def _get_user_targets(user_id: int, db: Session) -> tuple[float, float]:
    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    if profile:
        return profile.daily_calorie_target, profile.daily_protein_target
    return 2500, 120


@router.get("/daily")
def get_daily_nutrition(
    date: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import date as date_type

    if date:
        target_date = date_type.fromisoformat(date)
    else:
        target_date = date_type.today()

    meals = (
        db.query(Meal)
        .filter(Meal.user_id == current_user.id, Meal.date == target_date)
        .all()
    )

    total_cals = sum(item.calories or 0 for meal in meals for item in meal.items)
    total_prot = sum(item.protein or 0 for meal in meals for item in meal.items)
    total_carbs = sum(item.carbs or 0 for meal in meals for item in meal.items)
    total_fat = sum(item.fat or 0 for meal in meals for item in meal.items)

    calorie_target, protein_target = _get_user_targets(current_user.id, db)

    # Build meals with items for the response
    meal_list = []
    for meal in meals:
        meal_list.append({
            "id": meal.id,
            "meal_type": meal.meal_type.value if hasattr(meal.meal_type, 'value') else str(meal.meal_type),
            "date": str(meal.date),
            "notes": meal.notes,
            "items": [
                {
                    "id": item.id,
                    "food_name": item.food_name,
                    "quantity_g": item.quantity_g,
                    "calories": item.calories or 0,
                    "protein": item.protein or 0,
                    "carbs": item.carbs or 0,
                    "fat": item.fat or 0,
                    "confidence": item.confidence,
                    "is_estimate": item.is_estimate,
                }
                for item in meal.items
            ],
            "created_at": str(meal.created_at) if meal.created_at else None,
        })

    return {
        "date": str(target_date),
        "total_calories": total_cals,
        "total_protein": total_prot,
        "total_carbs": total_carbs,
        "total_fat": total_fat,
        "meals": meal_list,
        "calorie_target": calorie_target,
        "protein_target": protein_target,
    }


@router.get("/weekly")
def get_weekly_nutrition(
    start_date: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import date as date_type

    if start_date:
        sd = date_type.fromisoformat(start_date)
    else:
        today = date_type.today()
        sd = today - timedelta(days=today.weekday())  # Monday

    ed = sd + timedelta(days=6)

    meals = (
        db.query(Meal)
        .filter(
            Meal.user_id == current_user.id,
            Meal.date >= sd,
            Meal.date <= ed,
        )
        .all()
    )

    calorie_target, protein_target = _get_user_targets(current_user.id, db)

    daily_data = []
    total_cals = 0.0
    total_prot = 0.0

    for i in range(7):
        d = sd + timedelta(days=i)
        day_meals = [m for m in meals if m.date == d]
        day_cals = sum(item.calories or 0 for m in day_meals for item in m.items)
        day_prot = sum(item.protein or 0 for m in day_meals for item in m.items)
        total_cals += day_cals
        total_prot += day_prot
        daily_data.append({
            "date": str(d),
            "calories": day_cals,
            "protein": day_prot,
        })

    days_tracked = sum(1 for d in daily_data if d["calories"] > 0 or d["protein"] > 0)

    return {
        "start_date": str(sd),
        "end_date": str(ed),
        "daily_data": daily_data,
        "total_calories": total_cals,
        "total_protein": total_prot,
        "avg_calories": total_cals / days_tracked if days_tracked > 0 else 0,
        "avg_protein": total_prot / days_tracked if days_tracked > 0 else 0,
        "days_tracked": days_tracked,
        "meals_logged": len(meals),
        "calorie_target": calorie_target,
        "protein_target": protein_target,
    }


@router.get("/monthly")
def get_monthly_nutrition(
    month: int = Query(...),
    year: int = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from datetime import date as date_type

    _, num_days = calendar.monthrange(year, month)
    start_date = date_type(year, month, 1)
    end_date = date_type(year, month, num_days)

    meals = (
        db.query(Meal)
        .filter(
            Meal.user_id == current_user.id,
            Meal.date >= start_date,
            Meal.date <= end_date,
        )
        .all()
    )

    total_cals = sum(item.calories or 0 for meal in meals for item in meal.items)
    total_prot = sum(item.protein or 0 for meal in meals for item in meal.items)
    days_tracked = len(set(meal.date for meal in meals))

    return MonthlyNutrition(
        month=month,
        year=year,
        average_calories=total_cals / days_tracked if days_tracked > 0 else 0,
        average_protein=total_prot / days_tracked if days_tracked > 0 else 0,
        days_tracked=days_tracked,
    )
