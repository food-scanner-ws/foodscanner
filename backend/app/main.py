from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import engine, Base
from app.config import settings
from app.routers import auth, profile, food, meals, nutrition, analyze
from app.services.scheduler import start_scheduler
from app.seed_data import seed_database
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up...")
    Base.metadata.create_all(bind=engine)
    seed_database()
    start_scheduler()
    yield
    # Shutdown
    logger.info("Shutting down...")

app = FastAPI(title="FoodScanner API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(food.router)
app.include_router(meals.router)
app.include_router(nutrition.router)
app.include_router(analyze.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to FoodScanner API"}
