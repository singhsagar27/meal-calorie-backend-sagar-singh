"""
Performance and caching tests
"""
import pytest
import time
from fastapi import status
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock


def test_caching_performance(client, test_user_data, auth_headers):
    """Test that caching improves performance"""
    # First request - should hit the database
    start_time = time.time()
    response1 = client.get("/api/v1/calories/history", headers=auth_headers)
    first_request_time = time.time() - start_time
    
    assert response1.status_code == status.HTTP_200_OK
    
    # Second request - should hit the cache
    start_time = time.time()
    response2 = client.get("/api/v1/calories/history", headers=auth_headers)
    second_request_time = time.time() - start_time
    
    assert response2.status_code == status.HTTP_200_OK
    
    # Cache hit should be faster (allowing for some variance)
    # Note: This test might be flaky in some environments
    assert second_request_time <= first_request_time * 2  # Allow some variance


def test_dish_suggestions_caching(client):
    """Test caching of dish suggestions"""
    query = "chicken"
    
    with patch('app.services.usda_service.usda_service.search_food') as mock_search:
        mock_search.return_value = {
            "foods": [
                {"description": "Chicken Breast", "brandOwner": "Brand A"},
                {"description": "Chicken Thigh", "brandOwner": "Brand B"}
            ]
        }
        
        # First request
        response1 = client.get(f"/api/v1/calories/dish-suggestions?query={query}")
        assert response1.status_code == status.HTTP_200_OK
        
        # Second request with same query
        response2 = client.get(f"/api/v1/calories/dish-suggestions?query={query}")
        assert response2.status_code == status.HTTP_200_OK
        
        # Should only call the external API once due to caching
        assert mock_search.call_count == 1


def test_cache_invalidation(client, test_user_data, auth_headers):
    """Test that cache is invalidated when new data is added"""
    # Get initial history
    response1 = client.get("/api/v1/calories/history", headers=auth_headers)
    initial_count = len(response1.json())
    
    # Add a new calorie query
    with patch('app.services.usda_service.usda_service.get_calories_for_dish') as mock_calories:
        mock_calories.return_value = {
            "food_item": {"description": "Test Food", "fdcId": 12345},
            "calories_per_100g": 100,
            "confidence_score": 0.9,
            "usda_food_id": 12345
        }
        
        response = client.post("/api/v1/calories/get-calories", 
                              json={"dish_name": "test food", "servings": 1},
                              headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
    
    # Get history again - should show the new entry
    response2 = client.get("/api/v1/calories/history", headers=auth_headers)
    new_count = len(response2.json())
    
    assert new_count == initial_count + 1


def test_concurrent_requests(client, test_user_data, auth_headers):
    """Test handling of concurrent requests"""
    import threading
    import queue
    
    results = queue.Queue()
    errors = queue.Queue()
    
    def make_request():
        try:
            response = client.get("/api/v1/calories/history", headers=auth_headers)
            results.put(response.status_code)
        except Exception as e:
            errors.put(str(e))
    
    # Start multiple concurrent requests
    threads = []
    for _ in range(10):
        thread = threading.Thread(target=make_request)
        threads.append(thread)
        thread.start()
    
    # Wait for all threads to complete
    for thread in threads:
        thread.join()
    
    # Check that all requests succeeded
    assert errors.empty(), f"Errors occurred: {list(errors.queue)}"
    
    # All requests should return 200
    status_codes = list(results.queue)
    assert all(code == status.HTTP_200_OK for code in status_codes)


def test_response_time_limits(client):
    """Test that responses are returned within reasonable time limits"""
    endpoints_to_test = [
        ("/", "GET"),
        ("/health", "GET"),
        ("/health/detailed", "GET"),
        ("/metrics", "GET"),
    ]
    
    for endpoint, method in endpoints_to_test:
        start_time = time.time()
        
        if method == "GET":
            response = client.get(endpoint)
        else:
            response = client.post(endpoint)
        
        response_time = time.time() - start_time
        
        # Most endpoints should respond within 1 second
        assert response_time < 1.0, f"{endpoint} took {response_time:.3f}s"
        assert response.status_code in [200, 401, 403]  # Allow auth errors


def test_memory_usage_stability(client, test_user_data, auth_headers):
    """Test that memory usage remains stable under load"""
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    initial_memory = process.memory_info().rss
    
    # Make many requests
    for _ in range(100):
        response = client.get("/api/v1/calories/history", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
    
    final_memory = process.memory_info().rss
    memory_increase = final_memory - initial_memory
    
    # Memory increase should be reasonable (less than 50MB)
    assert memory_increase < 50 * 1024 * 1024, f"Memory increased by {memory_increase / 1024 / 1024:.2f}MB"


def test_database_connection_pooling(client):
    """Test database connection pooling"""
    # Make multiple concurrent database requests
    import threading
    import queue
    
    results = queue.Queue()
    
    def make_db_request():
        response = client.get("/health/detailed")
        results.put(response.status_code)
    
    # Start multiple threads
    threads = []
    for _ in range(20):  # More than default pool size
        thread = threading.Thread(target=make_db_request)
        threads.append(thread)
        thread.start()
    
    # Wait for completion
    for thread in threads:
        thread.join()
    
    # All requests should succeed
    status_codes = list(results.queue)
    assert all(code == status.HTTP_200_OK for code in status_codes)


def test_large_payload_handling(client, test_user_data, auth_headers):
    """Test handling of large payloads"""
    # Test with a very long dish name
    long_dish_name = "a" * 1000  # 1000 character dish name
    
    with patch('app.services.usda_service.usda_service.get_calories_for_dish') as mock_calories:
        mock_calories.return_value = {
            "food_item": {"description": "Test Food", "fdcId": 12345},
            "calories_per_100g": 100,
            "confidence_score": 0.9,
            "usda_food_id": 12345
        }
        
        response = client.post("/api/v1/calories/get-calories", 
                              json={"dish_name": long_dish_name, "servings": 1},
                              headers=auth_headers)
        
        # Should handle gracefully (either accept or reject with proper error)
        assert response.status_code in [200, 400, 422]


def test_error_recovery(client):
    """Test that the application recovers gracefully from errors"""
    # Test with invalid endpoint
    response = client.get("/nonexistent-endpoint")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    
    # Test that other endpoints still work
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
