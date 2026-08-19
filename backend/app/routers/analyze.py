from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.auth import get_current_user
from app.services.inference import analyze_food_image
from app.config import settings

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze-food")
async def analyze_food(
    image: UploadFile = File(...),
    reference_object: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if image.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid image type. Only jpeg, png, and webp are allowed.",
        )

    file_bytes = await image.read()
    max_bytes = settings.MAX_IMAGE_SIZE_MB * 1024 * 1024
    if len(file_bytes) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"Image too large. Maximum size is {settings.MAX_IMAGE_SIZE_MB} MB.",
        )

    result = await analyze_food_image(file_bytes, db, reference_object=reference_object)
    return result
