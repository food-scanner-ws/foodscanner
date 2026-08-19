import io
import torch
from PIL import Image
from typing import List, Optional
from transformers import BlipProcessor, BlipForConditionalGeneration
from .base import BaseFoodModel, FoodDetectionResult, DetectedFood
from app.config import settings
import asyncio

INDIAN_FOOD_VOCAB = [
    "rice", "roti", "chapati", "dal", "curry", "paneer", 
    "dosa", "idli", "sambar", "naan", "biryani", "samosa",
    "chutney", "tikka", "masala"
]

class BlipFoodModel(BaseFoodModel):
    def __init__(self):
        self.processor = None
        self.model = None
        self.device = None

    def _load_model(self):
        if self.model is not None:
            return
        
        try:
            if settings.MODEL_DEVICE == 'auto':
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
            else:
                self.device = settings.MODEL_DEVICE

            model_id = "Salesforce/blip-image-captioning-base"
            self.processor = BlipProcessor.from_pretrained(model_id)
            self.model = BlipForConditionalGeneration.from_pretrained(model_id).to(self.device)
            self.model.eval()
        except Exception as e:
            raise RuntimeError(f"Failed to load BLIP model: {e}")

    async def detect_food(self, image_bytes: bytes) -> FoodDetectionResult:
        # Load lazily
        if self.model is None:
            # Running synchronous loading in a thread to not block event loop
            await asyncio.to_thread(self._load_model)

        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            width, height = image.size
        except Exception as e:
            raise ValueError(f"Invalid image format: {e}")

        # Run inference in a thread
        caption = await asyncio.to_thread(self._generate_caption, image)
        
        # Parse caption to extract food items
        caption_lower = caption.lower()
        
        items = []
        for food in INDIAN_FOOD_VOCAB:
            if food in caption_lower:
                items.append(DetectedFood(
                    name=food,
                    confidence=0.85, # BLIP base doesn't give direct confidences for words easily
                    bounding_box=[0.1, 0.1, 0.9, 0.9], # Fallback full-image box
                    area_fraction=0.5
                ))
        
        if not items:
            # Fallback if no specific Indian food is found, but it might be food
            items.append(DetectedFood(
                name="unknown food",
                confidence=0.5,
                bounding_box=[0.1, 0.1, 0.9, 0.9],
                area_fraction=0.8
            ))

        return FoodDetectionResult(
            items=items,
            image_width=width,
            image_height=height,
            reference_object_detected=False,
            reference_object_scale=None
        )

    def _generate_caption(self, image: Image.Image) -> str:
        inputs = self.processor(image, return_tensors="pt").to(self.device)
        with torch.no_grad():
            out = self.model.generate(**inputs, max_new_tokens=50)
        return self.processor.decode(out[0], skip_special_tokens=True)

    def get_model_info(self) -> dict:
        return {
            "name": "blip-image-captioning-base",
            "version": "transformers-blip"
        }
