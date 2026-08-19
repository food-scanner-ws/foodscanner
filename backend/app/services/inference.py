import httpx
from app.config import settings
from sqlalchemy.orm import Session
from app.models.food import Food
from app.services.nutrition import calculate_item_nutrition
import logging

logger = logging.getLogger(__name__)


def fuzzy_match_food(name: str, db: Session) -> Food | None:
    """Match a detected food name to the nutrition database.
    
    Uses case-insensitive substring matching. For production,
    consider using rapidfuzz or similar for better matching.
    """
    foods = db.query(Food).all()
    if not foods:
        return None

    name_lower = name.lower().strip()

    # Exact match first
    for f in foods:
        if f.name.lower() == name_lower:
            return f

    # Substring match
    for f in foods:
        if name_lower in f.name.lower() or f.name.lower() in name_lower:
            return f

    # Word overlap match
    name_words = set(name_lower.split())
    best_match = None
    best_overlap = 0
    for f in foods:
        food_words = set(f.name.lower().split())
        overlap = len(name_words & food_words)
        if overlap > best_overlap:
            best_overlap = overlap
            best_match = f

    return best_match if best_overlap > 0 else None


async def analyze_food_image(
    image_bytes: bytes,
    db: Session,
    reference_object: bool = False,
) -> dict:
    """Send image to the inference service and enrich results with nutrition data.
    
    The inference service is expected to return:
    {
        "items": [
            {"name": "rice", "quantity_g": 180, "confidence": 0.94, ...}
        ],
        ...
    }
    """
    inference_url = f"{settings.INFERENCE_URL}/api/analyze-food"

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            files = {"image": ("capture.jpg", image_bytes, "image/jpeg")}
            params = {"reference_object": str(reference_object).lower()}
            response = await client.post(inference_url, files=files, params=params)
            response.raise_for_status()
            data = response.json()
    except httpx.ConnectError:
        logger.warning("Inference service unreachable, using fallback mock response")
        data = {
            "items": [
                {"name": "Rice", "quantity_g": 150, "confidence": 0.85, "quantity_confidence": 0.6, "is_estimate": True},
                {"name": "Dal", "quantity_g": 120, "confidence": 0.82, "quantity_confidence": 0.55, "is_estimate": True},
            ],
            "model_info": {"name": "fallback-mock", "version": "1.0.0"},
            "processing_time_ms": 0,
        }
    except Exception as e:
        logger.error(f"Inference service error: {e}")
        raise

    enriched_items = []
    for item in data.get("items", []):
        quantity_g = item.get("quantity_g", item.get("estimated_grams", 100))
        confidence = item.get("confidence", 0.5)
        quantity_confidence = item.get("quantity_confidence", 0.5)
        is_estimate = item.get("is_estimate", True)

        matched_food = fuzzy_match_food(item["name"], db)

        if matched_food:
            nut = calculate_item_nutrition(quantity_g, matched_food)
            enriched_items.append({
                "name": matched_food.name,
                "food_id": matched_food.id,
                "quantity_g": quantity_g,
                "confidence": confidence,
                "quantity_confidence": quantity_confidence,
                "is_estimate": is_estimate,
                "bounding_box": item.get("bounding_box"),
                "calories_per_100g": matched_food.calories_per_100g,
                "protein_per_100g": matched_food.protein_per_100g,
                "carbs_per_100g": matched_food.carbs_per_100g,
                "fat_per_100g": matched_food.fat_per_100g,
                "calories": round(nut["calories"], 1),
                "protein": round(nut["protein"], 1),
            })
        else:
            enriched_items.append({
                "name": item["name"],
                "food_id": None,
                "quantity_g": quantity_g,
                "confidence": confidence,
                "quantity_confidence": quantity_confidence,
                "is_estimate": is_estimate,
                "bounding_box": item.get("bounding_box"),
                "calories_per_100g": 0,
                "protein_per_100g": 0,
                "carbs_per_100g": 0,
                "fat_per_100g": 0,
                "calories": 0,
                "protein": 0,
            })

    return {
        "items": enriched_items,
        "model_info": data.get("model_info", {"name": "unknown", "version": "0.0.0"}),
        "processing_time_ms": data.get("processing_time_ms", 0),
    }
