from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./foodscanner.db"
    SECRET_KEY: str = "supersecretkey_please_change_in_production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    INFERENCE_URL: str = "http://localhost:8001"
    
    SMTP_HOST: str = "smtp.example.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = "user@example.com"
    SMTP_PASSWORD: str = "password"
    REPORT_EMAIL: str = "noreply@example.com"
    
    CORS_ORIGINS: List[str] = ["*"]
    IMAGE_RETENTION: str = "delete"
    MAX_IMAGE_SIZE_MB: int = 10

    class Config:
        env_file = ".env"

settings = Settings()
