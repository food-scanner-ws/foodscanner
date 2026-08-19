import time
import logging
from fastapi import FastAPI, File, UploadFile, Query, HTTPException
from .config import settings
from .models.mock_model import MockFoodModel
from .food_classifier import FoodClassifier
from .quantity_estimator import QuantityEstimator
from .schemas import AnalysisResponse

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Food Scanner Inference API")

# Initialize components
classifier = FoodClassifier()
estimator = QuantityEstimator()
model = None


def get_model():
    global model
    if model is not None:
        return model

    if settings.MODEL_TYPE == "ollama":
        from .models.ollama_vision import OllamaVisionModel
        model = OllamaVisionModel(
            model_name=settings.OLLAMA_MODEL,
            ollama_url=settings.OLLAMA_URL,
        )
        logger.info(f"Using Ollama vision model: {settings.OLLAMA_MODEL}")
    elif settings.MODEL_TYPE == "blip":
        try:
            from .models.blip_model import BlipFoodModel
            model = BlipFoodModel()
            logger.info("Using BLIP model")
        except Exception as e:
            logger.warning(f"Failed to load BLIP model, falling back to mock: {e}")
            model = MockFoodModel()
    else:
        model = MockFoodModel()
        logger.info("Using mock model")

    return model


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}


@app.get("/api/model-info")
def model_info():
    return get_model().get_model_info()


@app.post("/api/analyze-food", response_model=AnalysisResponse)
async def analyze_food(
    image: UploadFile = File(...),
    reference_object: bool = Query(False),
):
    # Validate image
    allowed_types = ["image/jpeg", "image/png", "image/webp"]
    if image.content_type and image.content_type not in allowed_types:
        file_ext = image.filename.split(".")[-1].lower() if image.filename else ""
        if file_ext not in ["jpg", "jpeg", "png", "webp"]:
            raise HTTPException(status_code=400, detail="Unsupported file format. Use jpg, png, or webp.")

    image_bytes = await image.read()

    if len(image_bytes) > settings.MAX_IMAGE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"Image too large. Maximum size is {settings.MAX_IMAGE_SIZE_MB} MB.",
        )

    start_time = time.time()

    try:
        # 1. Model inference
        current_model = get_model()
        detection_result = await current_model.detect_food(image_bytes)

        # 2. Classification & standardization
        classified_items = classifier.classify_items(detection_result.items)

        # 3. Quantity estimation
        analyzed_items = estimator.estimate(classified_items)

        processing_time_ms = int((time.time() - start_time) * 1000)

        return AnalysisResponse(
            items=analyzed_items,
            model_info=current_model.get_model_info(),
            processing_time_ms=processing_time_ms,
        )
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
