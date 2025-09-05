from pydantic import BaseModel, EmailStr, field_validator, Field
from typing import Optional, List
from datetime import datetime
from app.core.validators import SimpleValidators

# Authentication Schemas
class UserRegister(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50, description="User's first name")
    last_name: str = Field(..., min_length=2, max_length=50, description="User's last name")
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=8, max_length=128, description="User's password")
    
    @field_validator('first_name')
    @classmethod
    def validate_first_name(cls, v):
        return SimpleValidators.validate_name(v, "First name")
    
    @field_validator('last_name')
    @classmethod
    def validate_last_name(cls, v):
        return SimpleValidators.validate_name(v, "Last name")
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        return SimpleValidators.validate_email_format(v)
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        return SimpleValidators.validate_password_strength(v)
    
    class Config:
        json_schema_extra = {
            "example": {
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "password": "SecurePass123!"
            }
        }

class UserLogin(BaseModel):
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., min_length=1, description="User's password")
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        return SimpleValidators.validate_email_format(v)
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "john.doe@example.com",
                "password": "SecurePass123!"
            }
        }

class UserResponse(BaseModel):
    id: int = Field(..., description="User's unique identifier")
    first_name: str = Field(..., description="User's first name")
    last_name: str = Field(..., description="User's last name")
    email: str = Field(..., description="User's email address")
    is_active: bool = Field(..., description="User's active status")
    created_at: datetime = Field(..., description="User's creation timestamp")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "is_active": True,
                "created_at": "2024-01-01T00:00:00Z"
            }
        }

class Token(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(..., description="Token type (bearer)")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                "token_type": "bearer",
                "expires_in": 1800
            }
        }

class TokenData(BaseModel):
    email: Optional[str] = None

# Calorie Query Schemas
class CalorieRequest(BaseModel):
    dish_name: str = Field(..., min_length=2, max_length=200, description="Name of the dish")
    servings: int = Field(..., ge=1, le=100, description="Number of servings")
    
    @field_validator('dish_name')
    @classmethod
    def validate_dish_name(cls, v):
        return SimpleValidators.validate_dish_name(v)
    
    @field_validator('servings')
    @classmethod
    def validate_servings(cls, v):
        return SimpleValidators.validate_servings(v)
    
    class Config:
        json_schema_extra = {
            "example": {
                "dish_name": "chicken biryani",
                "servings": 2
            }
        }

class CalorieResponse(BaseModel):
    dish_name: str = Field(..., description="Name of the dish")
    servings: int = Field(..., description="Number of servings")
    calories_per_serving: int = Field(..., description="Calories per serving")
    total_calories: int = Field(..., description="Total calories for all servings")
    source: str = Field(default="USDA FoodData Central", description="Data source")
    usda_food_id: Optional[str] = Field(None, description="USDA food database ID")
    confidence_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score for the match")
    
    class Config:
        json_schema_extra = {
            "example": {
                "dish_name": "chicken biryani",
                "servings": 2,
                "calories_per_serving": 280,
                "total_calories": 560,
                "source": "USDA FoodData Central",
                "usda_food_id": "12345",
                "confidence_score": 0.85
            }
        }

class CalorieQueryHistory(BaseModel):
    id: int = Field(..., description="Query ID")
    dish_name: str = Field(..., description="Name of the dish")
    servings: int = Field(..., description="Number of servings")
    calories_per_serving: int = Field(..., description="Calories per serving")
    total_calories: int = Field(..., description="Total calories")
    query_timestamp: datetime = Field(..., description="Query timestamp")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "dish_name": "chicken biryani",
                "servings": 2,
                "calories_per_serving": 280,
                "total_calories": 560,
                "query_timestamp": "2024-01-01T00:00:00Z"
            }
        }

class DishSuggestion(BaseModel):
    name: str = Field(..., description="Dish name")
    brand: Optional[str] = Field(None, description="Brand name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Chicken Biryani",
                "brand": "Brand A",
                "confidence": 0.85
            }
        }

class DishSuggestionsResponse(BaseModel):
    suggestions: List[DishSuggestion] = Field(..., description="List of dish suggestions")
    query: str = Field(..., description="Original search query")
    total_found: int = Field(..., description="Total number of suggestions found")
    
    class Config:
        json_schema_extra = {
            "example": {
                "suggestions": [
                    {
                        "name": "Chicken Biryani",
                        "brand": "Brand A",
                        "confidence": 0.85
                    }
                ],
                "query": "biryani",
                "total_found": 1
            }
        }

# Error Response Schema
class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error type")
    detail: Optional[str] = Field(None, description="Detailed error message")
    status_code: int = Field(..., description="HTTP status code")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "detail": "Invalid input data",
                "status_code": 422,
                "timestamp": "2024-01-01T00:00:00Z"
            }
        }

