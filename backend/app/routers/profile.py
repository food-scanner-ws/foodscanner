from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.profile import UserProfile
from app.schemas.profile import ProfileResponse, ProfileUpdate, ProfileSetup
from app.auth import get_current_user
from app.services.tdee import calculate_targets, project_weight

router = APIRouter(prefix="/api/profile", tags=["profile"])


def _profile_to_response(profile: UserProfile) -> dict:
    """Build response dict with computed BMR/TDEE."""
    data = {
        "id": profile.id,
        "user_id": profile.user_id,
        "daily_calorie_target": profile.daily_calorie_target,
        "daily_protein_target": profile.daily_protein_target,
        "body_weight_kg": profile.body_weight_kg,
        "height_cm": profile.height_cm,
        "age": profile.age,
        "activity_level": profile.activity_level.value if profile.activity_level else None,
        "goal": profile.goal.value if profile.goal else None,
        "created_at": profile.created_at,
        "updated_at": profile.updated_at,
        "bmr": None,
        "tdee": None,
    }

    if profile.body_weight_kg and profile.height_cm and profile.age and profile.activity_level:
        targets = calculate_targets(
            profile.body_weight_kg,
            profile.height_cm,
            profile.age,
            profile.activity_level.value if hasattr(profile.activity_level, 'value') else str(profile.activity_level),
            profile.goal.value if hasattr(profile.goal, 'value') else str(profile.goal or "maintain"),
        )
        data["bmr"] = targets["bmr"]
        data["tdee"] = targets["tdee"]

    return data


@router.get("")
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return _profile_to_response(profile)


@router.post("/setup")
def setup_profile(
    data: ProfileSetup,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Onboarding endpoint — called after registration.
    Accepts body stats and auto-calculates calorie/protein targets.
    """
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Calculate targets from body stats
    targets = calculate_targets(
        data.body_weight_kg,
        data.height_cm,
        data.age,
        data.activity_level.value,
        data.goal.value,
    )

    profile.body_weight_kg = data.body_weight_kg
    profile.height_cm = data.height_cm
    profile.age = data.age
    profile.activity_level = data.activity_level
    profile.goal = data.goal
    profile.daily_calorie_target = targets["daily_calorie_target"]
    profile.daily_protein_target = targets["daily_protein_target"]

    db.commit()
    db.refresh(profile)

    response = _profile_to_response(profile)
    response["calculated_targets"] = targets
    return response


@router.put("")
def update_profile(
    profile_data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    update_data = profile_data.model_dump(exclude_none=True)
    for key, value in update_data.items():
        setattr(profile, key, value)

    # Recalculate targets if body stats changed and all stats are present
    if profile.body_weight_kg and profile.height_cm and profile.age and profile.activity_level and profile.goal:
        recalc_fields = {"body_weight_kg", "height_cm", "age", "activity_level", "goal"}
        if recalc_fields & set(update_data.keys()):
            targets = calculate_targets(
                profile.body_weight_kg,
                profile.height_cm,
                profile.age,
                profile.activity_level.value if hasattr(profile.activity_level, 'value') else str(profile.activity_level),
                profile.goal.value if hasattr(profile.goal, 'value') else str(profile.goal),
            )
            # Only auto-update if user hasn't manually overridden
            if "daily_calorie_target" not in update_data:
                profile.daily_calorie_target = targets["daily_calorie_target"]
            if "daily_protein_target" not in update_data:
                profile.daily_protein_target = targets["daily_protein_target"]

    db.commit()
    db.refresh(profile)
    return _profile_to_response(profile)


@router.get("/weight-projection")
def get_weight_projection(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return 12-week weight projection based on current eating patterns."""
    from app.models.meal import Meal, MealItem
    from datetime import date, timedelta

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile or not profile.body_weight_kg:
        return {"projections": [], "message": "Profile not complete"}

    # Get average daily calories over last 14 days
    today = date.today()
    start = today - timedelta(days=14)
    meals = db.query(Meal).filter(
        Meal.user_id == current_user.id,
        Meal.date >= start,
    ).all()

    total_calories = sum(item.calories or 0 for meal in meals for item in meal.items)
    days_with_data = len(set(meal.date for meal in meals))
    avg_daily = total_calories / days_with_data if days_with_data > 0 else 0

    # TDEE is the baseline — weight changes based on difference from TDEE (not target)
    tdee = profile.daily_calorie_target  # Use target as proxy if no TDEE stored
    if profile.body_weight_kg and profile.height_cm and profile.age and profile.activity_level:
        from app.services.tdee import calculate_tdee
        tdee = calculate_tdee(
            profile.body_weight_kg,
            profile.height_cm,
            profile.age,
            profile.activity_level.value if hasattr(profile.activity_level, 'value') else str(profile.activity_level),
        )

    projections = []
    for week in range(13):
        days = week * 7
        if avg_daily > 0:
            actual_diff = avg_daily - tdee
            change = (actual_diff * days) / 7700
            projected = round(profile.body_weight_kg + change, 1)
        else:
            projected = profile.body_weight_kg

        # Target trajectory
        goal_adj = {"lose": -500, "maintain": 0, "gain": 400}.get(
            profile.goal.value if hasattr(profile.goal, 'value') else str(profile.goal or "maintain"), 0
        )
        target_diff = goal_adj
        target_change = (target_diff * days) / 7700
        target_weight = round(profile.body_weight_kg + target_change, 1)

        projections.append({
            "week": week,
            "projected_kg": projected,
            "target_kg": target_weight,
        })

    return {
        "projections": projections,
        "current_weight_kg": profile.body_weight_kg,
        "avg_daily_calories": round(avg_daily),
        "tdee": round(tdee),
        "days_tracked": days_with_data,
    }
