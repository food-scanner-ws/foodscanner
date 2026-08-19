from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MODEL_TYPE: str = 'ollama'  # 'mock', 'blip', or 'ollama'
    MODEL_DEVICE: str = 'auto'  # 'auto', 'cpu', 'cuda'
    OLLAMA_URL: str = 'http://localhost:11434'
    OLLAMA_MODEL: str = 'llama3.2-vision:11b'
    MAX_IMAGE_SIZE_MB: int = 10
    DEFAULT_CONFIDENCE_THRESHOLD: float = 0.5
    
    class Config:
        env_file = ".env"

settings = Settings()
