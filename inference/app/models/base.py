from abc import ABC, abstractmethod
from typing import List, Optional
from pydantic import BaseModel

class DetectedFood(BaseModel):
    name: str
    confidence: float
    bounding_box: Optional[List[float]] = None  # [x1, y1, x2, y2] normalized
    area_fraction: Optional[float] = None  # fraction of image area

class FoodDetectionResult(BaseModel):
    items: List[DetectedFood]
    image_width: int
    image_height: int
    reference_object_detected: bool = False
    reference_object_scale: Optional[float] = None  # pixels per cm

class BaseFoodModel(ABC):
    @abstractmethod
    async def detect_food(self, image_bytes: bytes) -> FoodDetectionResult:
        pass
    
    @abstractmethod
    def get_model_info(self) -> dict:
        pass
