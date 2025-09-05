"""
Validation and error handling tests
"""
import pytest
from fastapi import status
from fastapi.testclient import TestClient


def test_user_registration_validation(client):
    """Test comprehensive user registration validation"""
    # Test missing fields
    response = client.post("/api/v1/auth/register", json={})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    # Test invalid first name
    invalid_names = [
        "",  # Empty
        "A",  # Too short
        "A" * 51,  # Too long
        "123",  # Numbers only
        "John@Doe",  # Special characters
    ]
    
    for name in invalid_names:
        response = client.post("/api/v1/auth/register", json={
            "first_name": name,
            "last_name": "Doe",
            "email": "test@example.com",
            "password": "ValidPass123!"
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    # Test invalid last name
    for name in invalid_names:
        response = client.post("/api/v1/auth/register", json={
            "first_name": "John",
            "last_name": name,
            "email": "test@example.com",
            "password": "ValidPass123!"
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_email_validation_edge_cases(client):
    """Test email validation edge cases"""
    invalid_emails = [
        "",  # Empty
        "plainaddress",  # No @
        "@missinglocal.com",  # Missing local part
        "missing@.com",  # Missing domain
        "missing@domain",  # Missing TLD
        "spaces in@email.com",  # Spaces
        "double@@email.com",  # Double @
        "email@domain..com",  # Double dots
        "email@domain.com.",  # Trailing dot
        ".email@domain.com",  # Leading dot
        "email@domain.com ",  # Trailing space
        " email@domain.com",  # Leading space
    ]
    
    for email in invalid_emails:
        response = client.post("/api/v1/auth/register", json={
            "first_name": "John",
            "last_name": "Doe",
            "email": email,
            "password": "ValidPass123!"
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_password_validation_comprehensive(client):
    """Test comprehensive password validation"""
    weak_passwords = [
        "",  # Empty
        "1234567",  # Too short
        "password",  # No complexity
        "PASSWORD",  # No lowercase, numbers, special chars
        "Password",  # No numbers, special chars
        "Password1",  # No special chars
        "Password!",  # No numbers
        "password123!",  # No uppercase
        "PASSWORD123!",  # No lowercase
        "Pass1!",  # Too short
        "a" * 129,  # Too long
        "123456789",  # Only numbers
        "!@#$%^&*()",  # Only special chars
        "abcdefgh",  # Only lowercase
        "ABCDEFGH",  # Only uppercase
    ]
    
    for password in weak_passwords:
        response = client.post("/api/v1/auth/register", json={
            "first_name": "John",
            "last_name": "Doe",
            "email": f"test{hash(password)}@example.com",
            "password": password
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_calorie_request_validation(client, auth_headers):
    """Test calorie request validation"""
    # Test missing fields
    response = client.post("/api/v1/calories/get-calories", json={}, headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    # Test invalid dish name
    invalid_dish_names = [
        "",  # Empty
        "A",  # Too short
        "A" * 201,  # Too long
        "Dish@#$%",  # Invalid characters
    ]
    
    for dish_name in invalid_dish_names:
        response = client.post("/api/v1/calories/get-calories", 
                              json={"dish_name": dish_name, "servings": 1},
                              headers=auth_headers)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    # Test invalid servings
    invalid_servings = [
        0,  # Zero
        -1,  # Negative
        101,  # Too many
        "not_a_number",  # Not a number
        1.5,  # Decimal (should be integer)
    ]
    
    for servings in invalid_servings:
        response = client.post("/api/v1/calories/get-calories", 
                              json={"dish_name": "test dish", "servings": servings},
                              headers=auth_headers)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_dish_suggestions_validation(client):
    """Test dish suggestions validation"""
    # Test empty query
    response = client.get("/api/v1/calories/dish-suggestions?query=")
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    # Test query too short
    response = client.get("/api/v1/calories/dish-suggestions?query=a")
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    # Test invalid limit
    invalid_limits = [
        0,  # Zero
        -1,  # Negative
        21,  # Too many
        "not_a_number",  # Not a number
    ]
    
    for limit in invalid_limits:
        response = client.get(f"/api/v1/calories/dish-suggestions?query=chicken&limit={limit}")
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_history_limit_validation(client, auth_headers):
    """Test history limit validation"""
    # Test invalid limits
    invalid_limits = [
        0,  # Zero
        -1,  # Negative
        101,  # Too many
        "not_a_number",  # Not a number
    ]
    
    for limit in invalid_limits:
        response = client.get(f"/api/v1/calories/history?limit={limit}", headers=auth_headers)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_unicode_handling(client, test_user_data, auth_headers):
    """Test handling of Unicode characters"""
    # Test Unicode in dish name
    unicode_dish = "🍗 Chicken Biryani 🍚"
    
    with patch('app.services.usda_service.usda_service.get_calories_for_dish') as mock_calories:
        mock_calories.return_value = {
            "food_item": {"description": "Test Food", "fdcId": 12345},
            "calories_per_100g": 100,
            "confidence_score": 0.9,
            "usda_food_id": 12345
        }
        
        response = client.post("/api/v1/calories/get-calories", 
                              json={"dish_name": unicode_dish, "servings": 1},
                              headers=auth_headers)
        
        # Should handle Unicode gracefully
        assert response.status_code in [200, 400, 404, 422]


def test_sql_injection_validation(client, test_user_data, auth_headers):
    """Test protection against SQL injection in various fields"""
    sql_injection_attempts = [
        "'; DROP TABLE users; --",
        "' OR '1'='1",
        "'; INSERT INTO users VALUES ('hacker', 'password'); --",
        "' UNION SELECT * FROM users --",
    ]
    
    for injection in sql_injection_attempts:
        # Test in dish name
        response = client.post("/api/v1/calories/get-calories", 
                              json={"dish_name": injection, "servings": 1},
                              headers=auth_headers)
        
        # Should not crash or return sensitive data
        assert response.status_code in [200, 400, 404, 422]
        
        # Test in dish suggestions query
        response = client.get(f"/api/v1/calories/dish-suggestions?query={injection}")
        assert response.status_code in [200, 400, 422]


def test_xss_protection(client, test_user_data, auth_headers):
    """Test protection against XSS attacks"""
    xss_attempts = [
        "<script>alert('xss')</script>",
        "javascript:alert('xss')",
        "<img src=x onerror=alert('xss')>",
        "';alert('xss');//",
    ]
    
    for xss in xss_attempts:
        # Test in dish name
        response = client.post("/api/v1/calories/get-calories", 
                              json={"dish_name": xss, "servings": 1},
                              headers=auth_headers)
        
        # Should handle gracefully without executing scripts
        assert response.status_code in [200, 400, 404, 422]
        
        # Check that response doesn't contain the script
        if response.status_code == 200:
            assert "<script>" not in response.text
            assert "javascript:" not in response.text


def test_boundary_value_validation(client, test_user_data, auth_headers):
    """Test boundary value validation"""
    # Test minimum valid values
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": "ab", "servings": 1},
                          headers=auth_headers)
    assert response.status_code in [200, 404, 422]  # 404 if dish not found
    
    # Test maximum valid values
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": "a" * 200, "servings": 100},
                          headers=auth_headers)
    assert response.status_code in [200, 404, 422]  # 404 if dish not found
    
    # Test just over maximum
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": "a" * 201, "servings": 101},
                          headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_type_coercion_validation(client, auth_headers):
    """Test that type coercion is handled properly"""
    # Test string where number expected
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": "test", "servings": "not_a_number"},
                          headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    # Test number where string expected
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": 123, "servings": 1},
                          headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
