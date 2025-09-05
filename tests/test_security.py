"""
Security-related tests
"""
import pytest
from fastapi import status
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock


def test_rate_limiting(client):
    """Test rate limiting functionality"""
    # Make multiple requests quickly to trigger rate limiting
    for i in range(65):  # Exceed the default rate limit of 60/min
        response = client.get("/")
        if response.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
            assert "Rate limit exceeded" in response.json()["detail"]
            return
    
    # If we get here, rate limiting might not be working as expected
    pytest.fail("Rate limiting not triggered after 65 requests")


def test_security_headers(client):
    """Test that security headers are present"""
    response = client.get("/")
    
    # Check for security headers
    assert "X-Content-Type-Options" in response.headers
    assert "X-Frame-Options" in response.headers
    assert "X-XSS-Protection" in response.headers
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"


def test_cors_headers(client):
    """Test CORS headers"""
    response = client.options("/", headers={"Origin": "http://localhost:3000"})
    
    # CORS headers should be present
    assert "Access-Control-Allow-Origin" in response.headers
    assert "Access-Control-Allow-Methods" in response.headers


def test_authentication_required(client):
    """Test that protected endpoints require authentication"""
    response = client.post("/api/v1/calories/get-calories", json={
        "dish_name": "test dish",
        "servings": 1
    })
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Authentication credentials required" in response.json()["detail"]


def test_invalid_token(client):
    """Test handling of invalid authentication tokens"""
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": "test dish", "servings": 1},
                          headers={"Authorization": "Bearer invalid_token"})
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Could not validate credentials" in response.json()["detail"]


def test_malformed_token(client):
    """Test handling of malformed authentication tokens"""
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": "test dish", "servings": 1},
                          headers={"Authorization": "InvalidFormat token"})
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_password_validation(client):
    """Test password validation during registration"""
    weak_passwords = [
        "123456",  # Too short, no complexity
        "password",  # Too common
        "Password",  # No numbers or special chars
        "password123",  # No uppercase or special chars
        "PASSWORD123",  # No lowercase or special chars
        "Password123",  # No special chars
    ]
    
    for password in weak_passwords:
        response = client.post("/api/v1/auth/register", json={
            "first_name": "Test",
            "last_name": "User",
            "email": f"test{password}@example.com",
            "password": password
        })
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_email_validation(client):
    """Test email validation during registration"""
    invalid_emails = [
        "invalid-email",
        "@example.com",
        "test@",
        "test..test@example.com",
        "test@example",
    ]
    
    for email in invalid_emails:
        response = client.post("/api/v1/auth/register", json={
            "first_name": "Test",
            "last_name": "User",
            "email": email,
            "password": "ValidPass123!"
        })
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_input_sanitization(client, test_user_data, auth_headers):
    """Test input sanitization"""
    # Test with potentially malicious input
    malicious_inputs = [
        "<script>alert('xss')</script>",
        "'; DROP TABLE users; --",
        "../../etc/passwd",
        "null\x00byte",
    ]
    
    for malicious_input in malicious_inputs:
        response = client.post("/api/v1/calories/get-calories", 
                              json={
                                  "dish_name": malicious_input,
                                  "servings": 1
                              },
                              headers=auth_headers)
        
        # Should not crash the application
        assert response.status_code in [200, 400, 404, 422]


def test_sql_injection_protection(client, test_user_data):
    """Test SQL injection protection"""
    # Try to register with SQL injection attempt
    response = client.post("/api/v1/auth/register", json={
        "first_name": "'; DROP TABLE users; --",
        "last_name": "Test",
        "email": "sqlinjection@example.com",
        "password": "ValidPass123!"
    })
    
    # Should handle gracefully without crashing
    assert response.status_code in [201, 422]


def test_brute_force_protection(client, test_user_data):
    """Test brute force protection on login"""
    # Register a user first
    client.post("/api/v1/auth/register", json=test_user_data)
    
    # Try multiple failed login attempts
    for i in range(15):  # Exceed auth rate limit
        response = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": "wrong_password"
        })
        
        if response.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
            assert "Rate limit exceeded" in response.json()["detail"]
            return
    
    # If we get here, brute force protection might not be working
    pytest.fail("Brute force protection not triggered after 15 failed attempts")
