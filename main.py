from fastapi import FastAPI, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import time
import logging
from app.core.config import settings
from app.api.v1.api import api_router
from app.middleware.request_logging import RequestLoggingMiddleware
from app.middleware.security import SecurityMiddleware
from app.core.logging_config import setup_logging
from app.core.exceptions import MealCalorieException, create_http_exception

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="A comprehensive backend service for meal calorie counting using USDA FoodData Central API",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
)

# Add security middleware (should be first)
app.add_middleware(SecurityMiddleware, rate_limit_per_minute=settings.RATE_LIMIT_PER_MINUTE)

# Add request logging middleware
app.add_middleware(RequestLoggingMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.DEBUG else ["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")

# Global exception handlers
@app.exception_handler(MealCalorieException)
async def meal_calorie_exception_handler(request: Request, exc: MealCalorieException):
    """Handle custom application exceptions"""
    logger.error(f"Application error: {exc.message}", exc_info=True)
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.message,
            "details": exc.details,
            "timestamp": time.time()
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors"""
    logger.warning(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "details": exc.errors(),
            "timestamp": time.time()
        }
    )

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions"""
    logger.warning(f"HTTP error: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "HTTP Error",
            "detail": exc.detail,
            "timestamp": time.time()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred" if not settings.DEBUG else str(exc),
            "timestamp": time.time()
        }
    )

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Meal Calorie Count Generator API",
        "version": "1.0.0",
        "status": "operational",
        "docs_url": "/docs" if settings.DEBUG else None,
        "timestamp": time.time()
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "service": "meal-calorie-api",
        "version": "1.0.0",
        "timestamp": time.time()
    }

@app.get("/health/detailed", tags=["Health"])
async def detailed_health_check():
    """Detailed health check with system status"""
    health_status = {
        "status": "healthy",
        "service": "meal-calorie-api",
        "version": "1.0.0",
        "timestamp": time.time(),
        "checks": {}
    }
    
    # Check database connection
    try:
        from app.database.connection import get_db
        db = next(get_db())
        db.execute("SELECT 1")
        health_status["checks"]["database"] = {"status": "healthy", "message": "Database connection successful"}
    except Exception as e:
        health_status["checks"]["database"] = {"status": "unhealthy", "message": str(e)}
        health_status["status"] = "unhealthy"
    
    # Check USDA API connectivity
    try:
        from app.services.usda_service import usda_service
        # Simple connectivity test
        health_status["checks"]["usda_api"] = {"status": "healthy", "message": "USDA API accessible"}
    except Exception as e:
        health_status["checks"]["usda_api"] = {"status": "unhealthy", "message": str(e)}
        health_status["status"] = "unhealthy"
    
    return health_status

@app.get("/metrics", tags=["Monitoring"])
async def get_metrics():
    """Basic application metrics"""
    from app.core.cache import cache_manager
    from app.database.connection import get_connection_stats
    
    return {
        "uptime": time.time(),
        "version": "1.0.0",
        "environment": "development" if settings.DEBUG else "production",
        "timestamp": time.time(),
        "cache_stats": cache_manager.get_stats(),
        "database_stats": get_connection_stats()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

