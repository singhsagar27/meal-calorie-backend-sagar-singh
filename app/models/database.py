from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class CalorieQuery(Base):
    __tablename__ = "calorie_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)  # Can be null for anonymous queries
    dish_name = Column(String(200), nullable=False)
    servings = Column(Integer, nullable=False)
    calories_per_serving = Column(Integer, nullable=False)
    total_calories = Column(Integer, nullable=False)
    usda_food_id = Column(String(50), nullable=True)
    query_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    raw_response = Column(Text, nullable=True)  # Store USDA API response for debugging

