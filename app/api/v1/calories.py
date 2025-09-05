from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database.connection import get_db
from app.models.database import User, CalorieQuery
from app.schemas.models import CalorieRequest, CalorieResponse, CalorieQueryHistory, DishSuggestionsResponse, DishSuggestion
from app.core.auth import get_current_active_user
from app.services.usda_service import usda_service
from app.core.cache import cache_manager
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/get-calories", response_model=CalorieResponse)
async def get_calories(
    request: CalorieRequest,
    current_user: Optional[User] = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get calorie information for a dish"""
    try:
        # Get calories from USDA API
        usda_result = await usda_service.get_calories_for_dish(request.dish_name)
        
        if not usda_result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Dish not found in USDA database"
            )
        
        # Calculate calories based on servings
        calories_per_100g = usda_result["calories_per_100g"]
        # Assuming 1 serving = 100g (standard serving size)
        calories_per_serving = calories_per_100g
        total_calories = calories_per_serving * request.servings
        
        # Create response
        response = CalorieResponse(
            dish_name=request.dish_name,
            servings=request.servings,
            calories_per_serving=calories_per_serving,
            total_calories=total_calories,
            usda_food_id=str(usda_result["usda_food_id"]),
            confidence_score=usda_result["confidence_score"]
        )
        
        # Store query in database if user is authenticated
        if current_user:
            query_record = CalorieQuery(
                user_id=current_user.id,
                dish_name=request.dish_name,
                servings=request.servings,
                calories_per_serving=calories_per_serving,
                total_calories=total_calories,
                usda_food_id=str(usda_result["usda_food_id"]),
                raw_response=str(usda_result["food_item"])
            )
            db.add(query_record)
            db.commit()
            
            # Invalidate user's history cache
            cache_manager.invalidate_user_cache(current_user.id)
            logger.info(f"Invalidated cache for user {current_user.id}")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing calorie request"
        )

@router.get("/history", response_model=List[CalorieQueryHistory])
async def get_calorie_history(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    limit: int = 10
):
    """
    Get user's calorie query history
    
    - **limit**: Maximum number of history entries to return (default: 10, max: 100)
    
    Returns paginated list of user's calorie calculation history.
    """
    # Validate limit
    if limit > 100:
        limit = 100
    if limit < 1:
        limit = 10
    
    # Check cache first
    cache_key = f"user_{current_user.id}_history_{limit}"
    cached_result = cache_manager.get(cache_key)
    if cached_result is not None:
        logger.info(f"Cache hit for user {current_user.id} history")
        return cached_result
    
    try:
        queries = db.query(CalorieQuery).filter(
            CalorieQuery.user_id == current_user.id
        ).order_by(
            CalorieQuery.query_timestamp.desc()
        ).limit(limit).all()
        
        # Cache the result
        cache_manager.set(cache_key, queries)
        logger.info(f"Retrieved {len(queries)} history entries for user {current_user.id}")
        
        return queries
        
    except Exception as e:
        logger.error(f"Error retrieving calorie history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving calorie history"
        )

@router.get("/dish-suggestions", response_model=DishSuggestionsResponse)
async def get_dish_suggestions(query: str, limit: int = 5):
    """
    Get dish suggestions based on partial input
    
    - **query**: Partial dish name to search for
    - **limit**: Maximum number of suggestions to return (default: 5, max: 20)
    
    Returns list of dish suggestions with confidence scores.
    """
    # Validate inputs
    if not query or len(query.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query must be at least 2 characters long"
        )
    
    if limit > 20:
        limit = 20
    if limit < 1:
        limit = 5
    
    query = query.strip()
    
    # Check cache first
    cache_key = f"dish_suggestions_{query.lower()}_{limit}"
    cached_result = cache_manager.get(cache_key)
    if cached_result is not None:
        logger.info(f"Cache hit for dish suggestions: {query}")
        return cached_result
    
    try:
        # Search USDA API for suggestions
        search_results = await usda_service.search_food(query, page_size=limit)
        
        if not search_results or "foods" not in search_results:
            result = DishSuggestionsResponse(
                suggestions=[],
                query=query,
                total_found=0
            )
            cache_manager.set(cache_key, result)
            return result
        
        suggestions = []
        for food in search_results["foods"][:limit]:
            match_result = usda_service.find_best_match([food], query)
            confidence = match_result.get("confidence_score", 0.0) if match_result else 0.0
            
            suggestions.append(DishSuggestion(
                name=food.get("description", ""),
                brand=food.get("brandOwner", ""),
                confidence=confidence
            ))
        
        result = DishSuggestionsResponse(
            suggestions=suggestions,
            query=query,
            total_found=len(suggestions)
        )
        
        # Cache the result
        cache_manager.set(cache_key, result)
        logger.info(f"Retrieved {len(suggestions)} suggestions for query: {query}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error fetching dish suggestions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error fetching suggestions"
        )

