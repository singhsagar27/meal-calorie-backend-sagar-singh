import pytest
import os
import tempfile
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import app
from app.database.connection import get_db
from app.models.database import Base
from app.core.cache import cache_manager
import logging

# Configure logging for tests
logging.basicConfig(level=logging.DEBUG)

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    echo=False  # Disable SQL logging in tests
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def client():
    """Create a test client with fresh database for each test"""
    # Clear cache before each test
    cache_manager.clear()
    
    # Create fresh database
    Base.metadata.create_all(bind=engine)
    
    with TestClient(app) as c:
        yield c
    
    # Clean up after test
    Base.metadata.drop_all(bind=engine)
    cache_manager.clear()

@pytest.fixture
def test_user_data():
    return {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "password": "TestPass123!"
    }

@pytest.fixture
def test_calorie_request():
    return {
        "dish_name": "chicken biryani",
        "servings": 2
    }

@pytest.fixture
def test_user_data_2():
    return {
        "first_name": "Jane",
        "last_name": "Smith",
        "email": "jane.smith@example.com",
        "password": "AnotherPass123!"
    }

@pytest.fixture
def mock_usda_response():
    return {
        "food_item": {"description": "Chicken Biryani", "fdcId": 12345},
        "calories_per_100g": 280,
        "confidence_score": 0.85,
        "usda_food_id": 12345
    }

@pytest.fixture
def mock_usda_search_response():
    return {
        "foods": [
            {"description": "Chicken Biryani", "brandOwner": "Brand A"},
            {"description": "Vegetable Biryani", "brandOwner": "Brand B"},
            {"description": "Lamb Biryani", "brandOwner": "Brand C"}
        ]
    }

@pytest.fixture(autouse=True)
def cleanup_test_files():
    """Clean up test files after each test"""
    yield
    # Clean up any test files created during tests
    test_files = ["test.db", "test.db-journal", "test.db-wal"]
    for file in test_files:
        if os.path.exists(file):
            try:
                os.remove(file)
            except OSError:
                pass


