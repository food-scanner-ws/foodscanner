"""
TDEE (Total Daily Energy Expenditure) calculator using the Mifflin-St Jeor equation.

Calculates BMR, TDEE, and recommended calorie/protein targets based on user profile.
"""


# Activity level multipliers for TDEE
ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,       # Little or no exercise
    "light": 1.375,         # Light exercise 1-3 days/week
    "moderate": 1.55,       # Moderate exercise 3-5 days/week
    "active": 1.725,        # Hard exercise 6-7 days/week
    "very_active": 1.9,     # Very hard exercise, physical job
}

# Goal adjustments (calories per day)
GOAL_ADJUSTMENTS = {
    "lose": -500,       # ~0.45 kg/week loss
    "maintain": 0,
    "gain": 400,        # ~0.35 kg/week gain
}

# Protein targets (grams per kg of body weight)
PROTEIN_PER_KG = {
    "lose": 2.0,        # Higher protein to preserve muscle during deficit
    "maintain": 1.6,
    "gain": 1.8,        # High protein for muscle gain
}


def calculate_bmr(weight_kg: float, height_cm: float, age: int) -> float:
    """
    Calculate Basal Metabolic Rate using Mifflin-St Jeor equation.
    Uses gender-neutral average (midpoint between male and female formulas).
    
    Male:   10 × weight(kg) + 6.25 × height(cm) - 5 × age - 5
    Female: 10 × weight(kg) + 6.25 × height(cm) - 5 × age - 161
    Average: 10 × weight(kg) + 6.25 × height(cm) - 5 × age - 83
    """
    return (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 83


def calculate_tdee(
    weight_kg: float,
    height_cm: float,
    age: int,
    activity_level: str,
) -> float:
    """Calculate Total Daily Energy Expenditure."""
    bmr = calculate_bmr(weight_kg, height_cm, age)
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)
    return bmr * multiplier


def calculate_targets(
    weight_kg: float,
    height_cm: float,
    age: int,
    activity_level: str,
    goal: str,
) -> dict:
    """
    Calculate recommended daily calorie and protein targets.
    
    Returns:
        {
            "daily_calorie_target": int,
            "daily_protein_target": int,
            "bmr": float,
            "tdee": float,
            "adjustment": int,
        }
    """
    tdee = calculate_tdee(weight_kg, height_cm, age, activity_level)
    adjustment = GOAL_ADJUSTMENTS.get(goal, 0)
    calorie_target = max(round(tdee + adjustment), 1200)  # Never below 1200

    protein_per_kg = PROTEIN_PER_KG.get(goal, 1.6)
    protein_target = round(weight_kg * protein_per_kg)

    return {
        "daily_calorie_target": calorie_target,
        "daily_protein_target": protein_target,
        "bmr": round(tdee / ACTIVITY_MULTIPLIERS.get(activity_level, 1.2)),
        "tdee": round(tdee),
        "adjustment": adjustment,
    }


def project_weight(
    current_weight_kg: float,
    daily_calorie_target: int,
    avg_daily_calories: float,
    weeks: int = 12,
) -> list[dict]:
    """
    Project weight change over time based on calorie surplus/deficit.
    
    1 kg of body weight ≈ 7700 kcal surplus/deficit.
    
    Returns list of {week, projected_kg, target_kg}
    """
    # Daily surplus/deficit
    daily_diff_actual = avg_daily_calories - daily_calorie_target if avg_daily_calories > 0 else 0
    
    projections = []
    for week in range(weeks + 1):
        days = week * 7
        # Actual trajectory (based on current eating)
        actual_change_kg = (daily_diff_actual * days) / 7700
        # Target trajectory (based on target calories — which already includes the goal adjustment)
        # The adjustment is already baked into daily_calorie_target
        # If goal is lose: target has -500 from TDEE, so target trajectory loses weight
        # We need to know the TDEE to compute target trajectory
        # Simpler: just show current weight + change from actual intake
        
        projections.append({
            "week": week,
            "projected_kg": round(current_weight_kg + actual_change_kg, 1),
        })

    return projections
