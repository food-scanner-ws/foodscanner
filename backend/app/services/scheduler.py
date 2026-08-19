from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.database import SessionLocal
from app.models.user import User
from app.models.profile import UserProfile
from app.services.email_report import send_weekly_report
from datetime import datetime, timedelta, date
from collections import defaultdict
from app.models.meal import Meal, MealItem
import logging
import asyncio

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


def _calculate_weekly_data(db, user_id: int, start_date: date, end_date: date) -> dict | None:
    """Calculate weekly nutrition statistics for a user."""
    meals = (
        db.query(Meal)
        .filter(
            Meal.user_id == user_id,
            Meal.date >= start_date,
            Meal.date < end_date,
        )
        .all()
    )

    if not meals:
        return None

    # Aggregate per-day data
    daily_data: dict[date, dict] = defaultdict(lambda: {"calories": 0.0, "protein": 0.0})

    for meal in meals:
        for item in meal.items:
            daily_data[meal.date]["calories"] += item.calories or 0
            daily_data[meal.date]["protein"] += item.protein or 0

    days_tracked = len(daily_data)
    total_calories = sum(d["calories"] for d in daily_data.values())
    total_protein = sum(d["protein"] for d in daily_data.values())
    avg_calories = total_calories / days_tracked if days_tracked > 0 else 0
    avg_protein = total_protein / days_tracked if days_tracked > 0 else 0
    meals_logged = len(meals)

    # Notable days
    sorted_by_cal = sorted(daily_data.items(), key=lambda x: x[1]["calories"])
    sorted_by_prot = sorted(daily_data.items(), key=lambda x: x[1]["protein"], reverse=True)

    lowest_cal_day = sorted_by_cal[0]
    highest_cal_day = sorted_by_cal[-1]
    best_prot_day = sorted_by_prot[0]

    return {
        "total_calories": total_calories,
        "total_protein": total_protein,
        "avg_calories": avg_calories,
        "avg_protein": avg_protein,
        "days_tracked": days_tracked,
        "meals_logged": meals_logged,
        "daily_data": daily_data,
        "highest_calorie_day": f"{highest_cal_day[0].strftime('%A, %d %b')} — {int(highest_cal_day[1]['calories'])} kcal",
        "lowest_calorie_day": f"{lowest_cal_day[0].strftime('%A, %d %b')} — {int(lowest_cal_day[1]['calories'])} kcal",
        "best_protein_day": f"{best_prot_day[0].strftime('%A, %d %b')} — {best_prot_day[1]['protein']:.1f}g",
    }


async def generate_weekly_reports():
    """Generate and send weekly nutrition reports for all users."""
    logger.info("Generating weekly reports...")
    db = SessionLocal()
    try:
        users = db.query(User).all()
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=7)
        prev_start = start_date - timedelta(days=7)

        for user in users:
            # Get user profile for targets
            profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
            calorie_target = profile.daily_calorie_target if profile else 2500
            protein_target = profile.daily_protein_target if profile else 120

            # Current week
            current_week = _calculate_weekly_data(db, user.id, start_date, end_date)
            if current_week is None:
                logger.info(f"No meals logged for user {user.email}, skipping report")
                continue

            # Previous week for comparison
            prev_week = _calculate_weekly_data(db, user.id, prev_start, start_date)

            # Target achievement
            calorie_achievement = min(
                round((current_week["avg_calories"] / calorie_target) * 100), 100
            ) if calorie_target > 0 else 0
            protein_achievement = min(
                round((current_week["avg_protein"] / protein_target) * 100), 100
            ) if protein_target > 0 else 0

            # Week-over-week comparison
            prev_week_comparison = None
            if prev_week:
                cal_diff = current_week["avg_calories"] - prev_week["avg_calories"]
                prot_diff = current_week["avg_protein"] - prev_week["avg_protein"]
                cal_dir = "more" if cal_diff > 0 else "fewer"
                prot_dir = "more" if prot_diff > 0 else "less"
                prev_week_comparison = (
                    f"Compared to last week, you averaged {abs(int(cal_diff))} kcal {cal_dir} per day "
                    f"and {abs(prot_diff):.1f}g {prot_dir} protein per day."
                )

            # Generate summary
            summary_parts = []
            if current_week["days_tracked"] >= 6:
                summary_parts.append("Great consistency this week with tracking!")
            elif current_week["days_tracked"] >= 4:
                summary_parts.append("Good tracking frequency this week.")
            else:
                summary_parts.append("Try to track more days next week for better insights.")

            if calorie_achievement >= 90:
                summary_parts.append(f"You're right on target with calories at {calorie_achievement}% of your goal.")
            elif calorie_achievement >= 70:
                summary_parts.append(f"Your calorie intake is at {calorie_achievement}% of target — close to goal.")
            else:
                summary_parts.append(f"Calorie intake was {calorie_achievement}% of target — consider adjusting your meals.")

            if protein_achievement >= 90:
                summary_parts.append(f"Excellent protein intake at {protein_achievement}% of target.")
            elif protein_achievement >= 70:
                summary_parts.append(f"Protein is at {protein_achievement}% of target — good but room to improve.")
            else:
                summary_parts.append(f"Protein was only {protein_achievement}% of target — try adding more protein-rich foods.")

            data = {
                "start_date": start_date.strftime("%d %b %Y"),
                "end_date": (end_date - timedelta(days=1)).strftime("%d %b %Y"),
                "total_calories": current_week["total_calories"],
                "total_protein": current_week["total_protein"],
                "avg_calories": current_week["avg_calories"],
                "avg_protein": current_week["avg_protein"],
                "days_tracked": current_week["days_tracked"],
                "meals_logged": current_week["meals_logged"],
                "calorie_target": calorie_target,
                "protein_target": protein_target,
                "calorie_achievement": calorie_achievement,
                "protein_achievement": protein_achievement,
                "highest_calorie_day": current_week["highest_calorie_day"],
                "lowest_calorie_day": current_week["lowest_calorie_day"],
                "best_protein_day": current_week["best_protein_day"],
                "prev_week_comparison": prev_week_comparison,
                "summary": " ".join(summary_parts),
            }

            await send_weekly_report(user.email, data)

        logger.info("Weekly reports generation complete")
    except Exception as e:
        logger.error(f"Error generating weekly reports: {e}")
    finally:
        db.close()


def start_scheduler():
    """Start the APScheduler with weekly report job on Sundays at 8:00 AM."""
    scheduler.add_job(
        generate_weekly_reports,
        "cron",
        day_of_week="sun",
        hour=8,
        minute=0,
        id="weekly_report",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started — weekly reports will run every Sunday at 8:00 AM")
