# Meal Calorie Count Generator API - Complete Documentation

## Overview

The Meal Calorie Count Generator API is a comprehensive FastAPI backend service that allows users to calculate calorie counts for dishes using the USDA FoodData Central API. The service includes user authentication, rate limiting, caching, and advanced fuzzy matching for food items.

## Table of Contents

1. [Features](#features)
2. [Architecture](#architecture)
3. [API Endpoints](#api-endpoints)
4. [Authentication](#authentication)
5. [Error Handling](#error-handling)
6. [Security](#security)
7. [Performance](#performance)
8. [Testing](#testing)
9. [Deployment](#deployment)
10. [Monitoring](#monitoring)

## Features

### Core Features
- **User Authentication**: Secure JWT-based authentication with password hashing
- **Calorie Calculation**: Integration with USDA FoodData Central API
- **Fuzzy Matching**: Advanced algorithm to find the best matching food items
- **Query History**: Track user's calorie calculation history
- **Dish Suggestions**: Auto-complete suggestions for dish names

### Advanced Features
- **Rate Limiting**: Configurable rate limiting to prevent API abuse
- **Caching**: In-memory caching for improved performance
- **Connection Pooling**: Database connection management
- **Comprehensive Logging**: Structured logging with different levels
- **Security Headers**: Protection against common web vulnerabilities
- **Input Validation**: Comprehensive validation and sanitization
- **Health Checks**: Detailed health monitoring endpoints

## Architecture

### Tech Stack
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT with bcrypt password hashing
- **External API**: USDA FoodData Central API
- **Testing**: pytest with FastAPI TestClient
- **Migrations**: Alembic
- **Caching**: In-memory cache with TTL support

### Project Structure
```
backend-meal-calorie/
├── app/
│   ├── api/v1/           # API endpoints
│   ├── core/             # Core functionality
│   ├── database/         # Database configuration
│   ├── middleware/       # Custom middleware
│   ├── models/           # Database models
│   ├── schemas/          # Pydantic schemas
│   └── services/         # Business logic services
├── tests/                # Test suite
├── alembic/              # Database migrations
└── logs/                 # Application logs
```

## API Endpoints

### Base URL
```
http://localhost:8000
```

### Health & Monitoring

#### GET `/`
Root endpoint with API information.

**Response:**
```json
{
  "message": "Meal Calorie Count Generator API",
  "version": "1.0.0",
  "status": "operational",
  "docs_url": "/docs",
  "timestamp": 1640995200.0
}
```

#### GET `/health`
Basic health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "meal-calorie-api",
  "version": "1.0.0",
  "timestamp": 1640995200.0
}
```

#### GET `/health/detailed`
Detailed health check with system status.

**Response:**
```json
{
  "status": "healthy",
  "service": "meal-calorie-api",
  "version": "1.0.0",
  "timestamp": 1640995200.0,
  "checks": {
    "database": {
      "status": "healthy",
      "message": "Database connection successful"
    },
    "usda_api": {
      "status": "healthy",
      "message": "USDA API accessible"
    }
  }
}
```

#### GET `/metrics`
Application metrics and statistics.

**Response:**
```json
{
  "uptime": 1640995200.0,
  "version": "1.0.0",
  "environment": "development",
  "timestamp": 1640995200.0,
  "cache_stats": {
    "total_entries": 15,
    "memory_usage_estimate": 2048
  },
  "database_stats": {
    "pool_size": 10,
    "checked_in": 8,
    "checked_out": 2,
    "overflow": 0,
    "invalid": 0
  }
}
```

### Authentication

#### POST `/api/v1/auth/register`
Register a new user.

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "password": "SecurePass123!"
}
```

**Validation Rules:**
- `first_name`: 2-50 characters, letters only
- `last_name`: 2-50 characters, letters only
- `email`: Valid email format
- `password`: 8-128 characters, must contain uppercase, lowercase, digit, and special character

**Response (201 Created):**
```json
{
  "id": 1,
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### POST `/api/v1/auth/login`
Login user and get access token.

**Request Body:**
```json
{
  "email": "john.doe@example.com",
  "password": "SecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Calorie Calculation

#### POST `/api/v1/calories/get-calories`
Calculate calories for a dish (requires authentication).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "dish_name": "chicken biryani",
  "servings": 2
}
```

**Validation Rules:**
- `dish_name`: 2-200 characters, alphanumeric and common food characters
- `servings`: 1-100 integer

**Response (200 OK):**
```json
{
  "dish_name": "chicken biryani",
  "servings": 2,
  "calories_per_serving": 280,
  "total_calories": 560,
  "source": "USDA FoodData Central",
  "usda_food_id": "12345",
  "confidence_score": 0.85
}
```

#### GET `/api/v1/calories/history`
Get user's calorie query history (requires authentication).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `limit` (optional): Number of entries to return (default: 10, max: 100)

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "dish_name": "chicken biryani",
    "servings": 2,
    "calories_per_serving": 280,
    "total_calories": 560,
    "query_timestamp": "2024-01-01T00:00:00Z"
  }
]
```

#### GET `/api/v1/calories/dish-suggestions`
Get dish suggestions based on partial input.

**Query Parameters:**
- `query`: Partial dish name (minimum 2 characters)
- `limit` (optional): Number of suggestions (default: 5, max: 20)

**Response (200 OK):**
```json
{
  "suggestions": [
    {
      "name": "Chicken Biryani",
      "brand": "Brand A",
      "confidence": 0.85
    }
  ],
  "query": "biryani",
  "total_found": 1
}
```

## Authentication

### JWT Token
- **Algorithm**: HS256
- **Expiration**: 30 minutes (configurable)
- **Header Format**: `Authorization: Bearer <token>`

### Password Requirements
- Minimum 8 characters
- Maximum 128 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character
- Cannot be common passwords

### Security Features
- Password hashing with bcrypt
- JWT token validation
- Rate limiting on authentication endpoints
- Security audit logging
- Input sanitization

## Error Handling

### HTTP Status Codes
- `200 OK`: Successful request
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Access denied
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

### Error Response Format
```json
{
  "error": "ValidationError",
  "detail": "Invalid input data",
  "status_code": 422,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Common Error Scenarios
1. **Invalid Authentication**: Missing or invalid JWT token
2. **Validation Errors**: Invalid input data format or values
3. **Rate Limiting**: Too many requests from same IP
4. **External Service Errors**: USDA API unavailable
5. **Database Errors**: Connection or query failures

## Security

### Security Headers
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Content-Security-Policy: default-src 'self'`

### Rate Limiting
- **Authentication endpoints**: 10 requests/minute
- **Calorie endpoints**: 30 requests/minute
- **General endpoints**: 60 requests/minute
- **Health checks**: No limit

### Input Validation
- SQL injection protection
- XSS protection
- Path traversal protection
- Unicode handling
- Type coercion validation

### Security Audit Logging
- Failed login attempts
- Suspicious activity
- Rate limit violations
- Authentication events

## Performance

### Caching Strategy
- **User History**: 5 minutes TTL
- **Dish Suggestions**: 30 minutes TTL
- **USDA Search**: 1 hour TTL
- **USDA Food Details**: 2 hours TTL

### Database Optimization
- Connection pooling (10 connections)
- Connection recycling (1 hour)
- Pre-ping validation
- Optimized queries

### Performance Monitoring
- Request/response time logging
- Slow query detection (>5 seconds)
- Memory usage tracking
- Cache hit/miss ratios

## Testing

### Test Coverage
- **Unit Tests**: Core functionality
- **Integration Tests**: API endpoints
- **Security Tests**: Authentication and authorization
- **Performance Tests**: Load and stress testing
- **Validation Tests**: Input validation and error handling

### Running Tests
```bash
# Run all tests
python run_tests.py

# Run specific test categories
pytest tests/test_auth.py -v
pytest tests/test_calories.py -v
pytest tests/test_security.py -v
pytest tests/test_performance.py -v
pytest tests/test_validation.py -v

# Run with coverage
pytest --cov=app --cov-report=html
```

### Test Categories
1. **Authentication Tests**: User registration, login, token validation
2. **Calorie Tests**: Calorie calculation, history, suggestions
3. **Security Tests**: Rate limiting, input validation, XSS protection
4. **Performance Tests**: Caching, concurrent requests, memory usage
5. **Validation Tests**: Input validation, error handling, edge cases

## Deployment

### Environment Variables
```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/meal_calorie_db

# JWT Configuration
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# USDA API Configuration
USDA_API_KEY=your-usda-api-key-here
USDA_API_BASE_URL=https://api.nal.usda.gov/fdc/v1

# Application Configuration
APP_NAME=Meal Calorie Count Generator
DEBUG=False
HOST=0.0.0.0
PORT=8000

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
```

### Docker Deployment
```bash
# Build image
docker build -t meal-calorie-api .

# Run container
docker run -p 8000:8000 --env-file .env meal-calorie-api
```

### Production Considerations
- Use environment-specific configurations
- Enable HTTPS with proper certificates
- Set up database backups
- Configure log rotation
- Monitor resource usage
- Set up alerting

## Monitoring

### Health Checks
- Basic health endpoint for load balancers
- Detailed health checks for monitoring systems
- Database connectivity checks
- External API availability checks

### Metrics
- Request/response times
- Error rates
- Cache performance
- Database connection pool status
- Memory usage

### Logging
- Structured JSON logging
- Different log levels (DEBUG, INFO, WARNING, ERROR)
- Request/response logging
- Security event logging
- Performance monitoring

### Alerting
- Failed health checks
- High error rates
- Slow response times
- Security violations
- Resource exhaustion

## API Usage Examples

### Python Client Example
```python
import requests

# Register user
response = requests.post("http://localhost:8000/api/v1/auth/register", json={
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "password": "SecurePass123!"
})

# Login
response = requests.post("http://localhost:8000/api/v1/auth/login", json={
    "email": "john@example.com",
    "password": "SecurePass123!"
})
token = response.json()["access_token"]

# Get calories
headers = {"Authorization": f"Bearer {token}"}
response = requests.post("http://localhost:8000/api/v1/calories/get-calories", 
                        json={"dish_name": "chicken biryani", "servings": 2},
                        headers=headers)
print(response.json())
```

### JavaScript Client Example
```javascript
// Register user
const registerResponse = await fetch('http://localhost:8000/api/v1/auth/register', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    first_name: 'John',
    last_name: 'Doe',
    email: 'john@example.com',
    password: 'SecurePass123!'
  })
});

// Login
const loginResponse = await fetch('http://localhost:8000/api/v1/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'john@example.com',
    password: 'SecurePass123!'
  })
});
const { access_token } = await loginResponse.json();

// Get calories
const caloriesResponse = await fetch('http://localhost:8000/api/v1/calories/get-calories', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${access_token}`
  },
  body: JSON.stringify({
    dish_name: 'chicken biryani',
    servings: 2
  })
});
const calories = await caloriesResponse.json();
console.log(calories);
```

## Support

For issues, questions, or contributions, please refer to the project repository or contact the development team.

---

**Version**: 1.0.0  
**Last Updated**: January 2024  
**API Status**: Production Ready
