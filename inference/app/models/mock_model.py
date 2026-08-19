import asyncio
import random
import io
from PIL import Image
from typing import List
from .base import BaseFoodModel, FoodDetectionResult, DetectedFood

INDIAN_FOODS = [
    "rice", "roti", "chapati", "dal", "paneer butter masala",
    "dosa", "idli", "sambar", "chana masala", "biryani",
    "aloo gobi", "palak paneer", "naan", "tandoori chicken",
    "gulab jamun", "rasgulla", "samosa", "pakora"
]

class MockFoodModel(BaseFoodModel):
    async def detect_food(self, image_bytes: bytes) -> FoodDetectionResult:
        # Simulate processing delay
        delay = random.uniform(0.5, 1.5)
        await asyncio.sleep(delay)

        # Process image to get dimensions
        try:
            img = Image.open(io.BytesIO(image_bytes))
            width, height = img.size
        except Exception:
            width, height = 800, 600

        num_items = random.randint(2, 5)
        selected_foods = random.sample(INDIAN_FOODS, num_items)
        
        items = []
        for food in selected_foods:
            confidence = random.uniform(0.7, 0.98)
            # Generate random bounding box
            x1 = random.uniform(0.0, 0.5)
            y1 = random.uniform(0.0, 0.5)
            x2 = random.uniform(x1 + 0.1, 1.0)
            y2 = random.uniform(y1 + 0.1, 1.0)
            
            area_fraction = (x2 - x1) * (y2 - y1)
            
            items.append(DetectedFood(
                name=food,
                confidence=confidence,
                bounding_box=[x1, y1, x2, y2],
                area_fraction=area_fraction
            ))

        return FoodDetectionResult(
            items=items,
            image_width=width,
            image_height=height,
            reference_object_detected=False,
            reference_object_scale=None
        )

    def get_model_info(self) -> dict:
        return {
            "name": "mock-v1",
            "version": "1.0.0"
        }
