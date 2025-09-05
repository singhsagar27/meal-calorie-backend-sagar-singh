"""
Simple exception classes for the application
"""
from fastapi import HTTPException, status
from typing import Optional, Dict, Any


class MealCalorieException(Exception):
    """Base exception for the application"""
    def __init__(self, message: str, status_code: int = 500, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(MealCalorieException):
    """Custom validation error"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status.HTTP_422_UNPROCESSABLE_ENTITY, details)


class AuthenticationError(MealCalorieException):
    """Custom authentication error"""
    def __init__(self, message: str = "Authentication failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status.HTTP_401_UNAUTHORIZED, details)


class NotFoundError(MealCalorieException):
    """Custom not found error"""
    def __init__(self, message: str = "Resource not found", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status.HTTP_404_NOT_FOUND, details)


class ExternalServiceError(MealCalorieException):
    """Custom external service error"""
    def __init__(self, message: str = "External service error", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, status.HTTP_502_BAD_GATEWAY, details)


def create_http_exception(exception: MealCalorieException) -> HTTPException:
    """Convert custom exception to HTTPException"""
    return HTTPException(
        status_code=exception.status_code,
        detail={
            "error": exception.message,
            "details": exception.details
        }
    )