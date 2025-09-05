"""
Simple validators for the application
"""
import re
from typing import Any
from pydantic import validator


class SimpleValidators:
    """Simple validation methods"""
    
    @staticmethod
    def validate_email_format(email: str) -> str:
        """Basic email validation"""
        if not email or not isinstance(email, str):
            raise ValueError("Email is required")
        
        # Basic email regex
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise ValueError("Invalid email format")
        
        return email.lower()
    
    @staticmethod
    def validate_password_strength(password: str) -> str:
        """Basic password validation"""
        if not password or not isinstance(password, str):
            raise ValueError("Password is required")
        
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters long")
        
        if len(password) > 128:
            raise ValueError("Password cannot exceed 128 characters")
        
        # Check for character requirements
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
        
        if not has_upper:
            raise ValueError("Password must contain at least one uppercase letter")
        if not has_lower:
            raise ValueError("Password must contain at least one lowercase letter")
        if not has_digit:
            raise ValueError("Password must contain at least one digit")
        if not has_special:
            raise ValueError("Password must contain at least one special character")
        
        return password
    
    @staticmethod
    def validate_name(name: str, field_name: str = "Name") -> str:
        """Validate name fields"""
        if not name or not isinstance(name, str):
            raise ValueError(f"{field_name} is required")
        
        name = name.strip()
        if len(name) < 2:
            raise ValueError(f"{field_name} must be at least 2 characters long")
        
        if len(name) > 50:
            raise ValueError(f"{field_name} cannot exceed 50 characters")
        
        # Check for valid characters (letters, spaces, hyphens, apostrophes)
        if not re.match(r"^[a-zA-Z\s\-']+$", name):
            raise ValueError(f"{field_name} can only contain letters, spaces, hyphens, and apostrophes")
        
        return name.title()
    
    @staticmethod
    def validate_dish_name(dish_name: str) -> str:
        """Validate dish name"""
        if not dish_name or not isinstance(dish_name, str):
            raise ValueError("Dish name is required")
        
        dish_name = dish_name.strip()
        if len(dish_name) < 2:
            raise ValueError("Dish name must be at least 2 characters long")
        
        if len(dish_name) > 200:
            raise ValueError("Dish name cannot exceed 200 characters")
        
        # Check for valid characters (letters, numbers, spaces, common food characters)
        if not re.match(r"^[a-zA-Z0-9\s\-'&.,()]+$", dish_name):
            raise ValueError("Dish name contains invalid characters")
        
        return dish_name.title()
    
    @staticmethod
    def validate_servings(servings: int) -> int:
        """Validate servings count"""
        if not isinstance(servings, int):
            raise ValueError("Servings must be a number")
        
        if servings <= 0:
            raise ValueError("Servings must be greater than 0")
        
        if servings > 100:
            raise ValueError("Servings cannot exceed 100")
        
        return servings