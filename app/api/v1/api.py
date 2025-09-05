from fastapi import APIRouter
from app.api.v1 import auth, calories

api_router = APIRouter()

# Include authentication routes
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])

# Include calorie calculation routes
api_router.include_router(calories.router, prefix="/calories", tags=["calories"])


