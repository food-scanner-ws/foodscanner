from pydantic import BaseModel
from typing import List, Optional

class AnalyzedFoodItem(BaseModel):
    name: str
    quantity_g: float
    confidence: float
    quantity_confidence: float
    is_estimate: bool
    bounding_box: Optional[List[float]] = None

class ModelInfo(BaseModel):
    name: str
    version: str

class AnalysisResponse(BaseModel):
    items: List[AnalyzedFoodItem]
    model_info: ModelInfo
    processing_time_ms: int
