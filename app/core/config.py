from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database Configuration
    DATABASE_URL: str = "postgresql://username:password@localhost:5432/meal_calorie_db"
    
    # JWT Configuration
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # USDA API Configuration
    USDA_API_KEY: str = "your-usda-api-key-here"
    USDA_API_BASE_URL: str = "https://api.nal.usda.gov/fdc/v1"
    
    # Application Configuration
    APP_NAME: str = "Meal Calorie Count Generator"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 15
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

