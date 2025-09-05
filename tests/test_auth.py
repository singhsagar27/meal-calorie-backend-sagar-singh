import pytest
from fastapi import status
from unittest.mock import patch

def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "healthy"

def test_detailed_health_check(client):
    """Test detailed health check endpoint"""
    response = client.get("/health/detailed")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "status" in data
    assert "checks" in data
    assert "database" in data["checks"]

def test_metrics_endpoint(client):
    """Test metrics endpoint"""
    response = client.get("/metrics")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "uptime" in data
    assert "cache_stats" in data
    assert "database_stats" in data

def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "Meal Calorie Count Generator API" in data["message"]
    assert "version" in data
    assert "status" in data

def test_register_user(client, test_user_data):
    """Test user registration"""
    response = client.post("/api/v1/auth/register", json=test_user_data)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["email"] == test_user_data["email"]
    assert data["first_name"] == test_user_data["first_name"]
    assert data["last_name"] == test_user_data["last_name"]
    assert "password" not in data
    assert "id" in data
    assert data["is_active"] is True

def test_register_duplicate_user(client, test_user_data):
    """Test registering duplicate user"""
    # Register first user
    client.post("/api/v1/auth/register", json=test_user_data)
    
    # Try to register same user again
    response = client.post("/api/v1/auth/register", json=test_user_data)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Email already registered" in response.json()["detail"]

def test_login_user(client, test_user_data):
    """Test user login"""
    # Register user first
    client.post("/api/v1/auth/register", json=test_user_data)
    
    # Login
    login_data = {
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    }
    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "expires_in" in data
    assert data["expires_in"] > 0

def test_login_invalid_credentials(client, test_user_data):
    """Test login with invalid credentials"""
    # Register user first
    client.post("/api/v1/auth/register", json=test_user_data)
    
    # Try to login with wrong password
    login_data = {
        "email": test_user_data["email"],
        "password": "wrongpassword"
    }
    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Incorrect email or password" in response.json()["detail"]

def test_login_nonexistent_user(client):
    """Test login with non-existent user"""
    login_data = {
        "email": "nonexistent@example.com",
        "password": "password123"
    }
    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Incorrect email or password" in response.json()["detail"]

def test_register_with_weak_password(client):
    """Test registration with weak password"""
    weak_password_data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "weak@example.com",
        "password": "123456"  # Weak password
    }
    response = client.post("/api/v1/auth/register", json=weak_password_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_register_with_invalid_email(client):
    """Test registration with invalid email"""
    invalid_email_data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "invalid-email",
        "password": "ValidPass123!"
    }
    response = client.post("/api/v1/auth/register", json=invalid_email_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_register_with_missing_fields(client):
    """Test registration with missing required fields"""
    incomplete_data = {
        "first_name": "John",
        "email": "test@example.com"
        # Missing last_name and password
    }
    response = client.post("/api/v1/auth/register", json=incomplete_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_login_with_missing_fields(client):
    """Test login with missing required fields"""
    incomplete_data = {
        "email": "test@example.com"
        # Missing password
    }
    response = client.post("/api/v1/auth/login", json=incomplete_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


