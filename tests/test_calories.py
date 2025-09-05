import pytest
from fastapi import status
from unittest.mock import patch, AsyncMock

@pytest.fixture
def auth_headers(client, test_user_data):
    """Get authentication headers"""
    # Register and login user
    client.post("/api/v1/auth/register", json=test_user_data)
    login_response = client.post("/api/v1/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@patch('app.services.usda_service.usda_service.get_calories_for_dish')
def test_get_calories_success(mock_usda_service, client, test_calorie_request, auth_headers, mock_usda_response):
    """Test successful calorie calculation"""
    # Mock USDA service response
    mock_usda_service.return_value = mock_usda_response
    
    response = client.post("/api/v1/calories/get-calories", 
                          json=test_calorie_request, 
                          headers=auth_headers)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["dish_name"] == test_calorie_request["dish_name"]
    assert data["servings"] == test_calorie_request["servings"]
    assert data["calories_per_serving"] == 280
    assert data["total_calories"] == 560
    assert data["source"] == "USDA FoodData Central"
    assert data["usda_food_id"] == "12345"
    assert data["confidence_score"] == 0.85

@patch('app.services.usda_service.usda_service.get_calories_for_dish')
def test_get_calories_dish_not_found(mock_usda_service, client, test_calorie_request, auth_headers):
    """Test calorie calculation when dish is not found"""
    # Mock USDA service returning None
    mock_usda_service.return_value = None
    
    response = client.post("/api/v1/calories/get-calories", 
                          json=test_calorie_request, 
                          headers=auth_headers)
    
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert "Dish not found" in response.json()["detail"]

def test_get_calories_invalid_servings(client, auth_headers):
    """Test calorie calculation with invalid servings"""
    invalid_request = {
        "dish_name": "chicken biryani",
        "servings": 0  # Invalid servings
    }
    
    response = client.post("/api/v1/calories/get-calories", 
                          json=invalid_request, 
                          headers=auth_headers)
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_get_calories_unauthorized(client, test_calorie_request):
    """Test calorie calculation without authentication"""
    response = client.post("/api/v1/calories/get-calories", json=test_calorie_request)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

@patch('app.services.usda_service.usda_service.search_food')
def test_dish_suggestions(mock_search_food, client, mock_usda_search_response):
    """Test dish suggestions endpoint"""
    # Mock USDA search response
    mock_search_food.return_value = mock_usda_search_response
    
    response = client.get("/api/v1/calories/dish-suggestions?query=biryani&limit=2")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["suggestions"]) == 2
    assert data["query"] == "biryani"
    assert data["total_found"] == 2
    assert "Chicken Biryani" in data["suggestions"][0]["name"]

def test_dish_suggestions_empty_query(client):
    """Test dish suggestions with empty query"""
    response = client.get("/api/v1/calories/dish-suggestions?query=")
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_dish_suggestions_short_query(client):
    """Test dish suggestions with query too short"""
    response = client.get("/api/v1/calories/dish-suggestions?query=a")
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_get_calorie_history(client, auth_headers):
    """Test getting calorie query history"""
    response = client.get("/api/v1/calories/history", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert isinstance(response.json(), list)

def test_get_calorie_history_with_limit(client, auth_headers):
    """Test getting calorie query history with custom limit"""
    response = client.get("/api/v1/calories/history?limit=5", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert isinstance(response.json(), list)

def test_get_calorie_history_unauthorized(client):
    """Test getting calorie history without authentication"""
    response = client.get("/api/v1/calories/history")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

@patch('app.services.usda_service.usda_service.get_calories_for_dish')
def test_calorie_history_storage(mock_usda_service, client, test_calorie_request, auth_headers, mock_usda_response):
    """Test that calorie queries are stored in history"""
    mock_usda_service.return_value = mock_usda_response
    
    # Make a calorie request
    response = client.post("/api/v1/calories/get-calories", 
                          json=test_calorie_request, 
                          headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    
    # Check that it appears in history
    history_response = client.get("/api/v1/calories/history", headers=auth_headers)
    assert history_response.status_code == status.HTTP_200_OK
    history = history_response.json()
    assert len(history) == 1
    assert history[0]["dish_name"] == test_calorie_request["dish_name"]
    assert history[0]["servings"] == test_calorie_request["servings"]

@patch('app.services.usda_service.usda_service.get_calories_for_dish')
def test_multiple_calorie_queries(mock_usda_service, client, auth_headers, mock_usda_response):
    """Test multiple calorie queries"""
    mock_usda_service.return_value = mock_usda_response
    
    # Make multiple requests
    dishes = ["chicken biryani", "vegetable curry", "lamb stew"]
    for dish in dishes:
        response = client.post("/api/v1/calories/get-calories", 
                              json={"dish_name": dish, "servings": 1},
                              headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
    
    # Check history
    history_response = client.get("/api/v1/calories/history", headers=auth_headers)
    assert history_response.status_code == status.HTTP_200_OK
    history = history_response.json()
    assert len(history) == 3
    
    # Check that dishes are in history
    dish_names = [entry["dish_name"] for entry in history]
    for dish in dishes:
        assert dish in dish_names

def test_calorie_request_validation(client, auth_headers):
    """Test calorie request validation"""
    # Test missing dish name
    response = client.post("/api/v1/calories/get-calories", 
                          json={"servings": 1},
                          headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    # Test missing servings
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": "test dish"},
                          headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    # Test negative servings
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": "test dish", "servings": -1},
                          headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    # Test too many servings
    response = client.post("/api/v1/calories/get-calories", 
                          json={"dish_name": "test dish", "servings": 101},
                          headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


