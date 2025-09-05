import httpx
import logging
from typing import Optional, Dict, Any, List
from difflib import SequenceMatcher
from app.core.config import settings

logger = logging.getLogger(__name__)

class USDAService:
    """Service for interacting with USDA FoodData Central API"""
    
    def __init__(self):
        self.base_url = settings.USDA_API_BASE_URL
        self.api_key = settings.USDA_API_KEY
        self.search_endpoint = f"{self.base_url}/foods/search"
    
    async def search_food(self, query: str, page_size: int = 25) -> Optional[Dict[str, Any]]:
        """Search for food items in USDA database"""
        if not self.api_key or self.api_key == "your-usda-api-key-here":
            logger.warning("USDA API key not configured")
            return None
            
        params = {
            "query": query,
            "api_key": self.api_key,
            "pageSize": page_size,
            "dataType": ["Foundation", "SR Legacy", "Survey (FNDDS)"]
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(self.search_endpoint, params=params)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            logger.error("USDA API error: %s - %s", e.response.status_code, e.response.text)
            return None
        except httpx.TimeoutException:
            logger.error("USDA API request timed out")
            return None
        except httpx.RequestError as e:
            logger.error("Error calling USDA API: %s", e)
            return None
    
    def find_best_match(self, search_results: List[Dict], dish_name: str) -> Optional[Dict]:
        """Find the best matching food item using simple fuzzy matching"""
        if not search_results:
            return None
        
        best_match = None
        best_score = 0
        dish_name_lower = dish_name.lower()
        
        for food in search_results:
            food_name = food.get("description", "").lower()
            
            # Simple similarity score
            score = SequenceMatcher(None, food_name, dish_name_lower).ratio()
            
            # Boost score for partial matches
            if dish_name_lower in food_name:
                score += 0.2
            
            if score > best_score:
                best_score = score
                best_match = food
        
        # Return match if confidence is reasonable
        if best_score > 0.4:
            best_match["confidence_score"] = best_score
            return best_match
        
        return None
    
    def extract_calories(self, food_item: Dict) -> Optional[int]:
        """Extract calories per 100g from food item"""
        food_nutrients = food_item.get("foodNutrients", [])
        
        # Look for calories nutrient (USDA uses nutrient ID 1008)
        for nutrient in food_nutrients:
            nutrient_id = nutrient.get("nutrientId")
            if nutrient_id == 1008:
                value = nutrient.get("value")
                if value is not None:
                    return int(value)
        
        return None
    
    async def get_calories_for_dish(self, dish_name: str) -> Optional[Dict[str, Any]]:
        """Get calories for a dish from USDA API"""
        try:
            # Search for the dish
            search_results = await self.search_food(dish_name)
            
            if not search_results or "foods" not in search_results:
                logger.warning("No search results found for dish: %s", dish_name)
                return None
            
            foods = search_results["foods"]
            if not foods:
                logger.warning("No foods found in search results for: %s", dish_name)
                return None
            
            # Find best match
            best_match = self.find_best_match(foods, dish_name)
            if not best_match:
                logger.warning("No suitable match found for dish: %s", dish_name)
                return None
            
            # Extract calories
            calories_per_100g = self.extract_calories(best_match)
            if calories_per_100g is None:
                logger.warning("No calorie data found for food item: %s", best_match.get('description'))
                return None
            
            return {
                "food_item": best_match,
                "calories_per_100g": calories_per_100g,
                "confidence_score": best_match.get("confidence_score", 0.0),
                "usda_food_id": best_match.get("fdcId")
            }
            
        except Exception as e:
            logger.error("Error getting calories for dish %s: %s", dish_name, e)
            return None

# Global instance
usda_service = USDAService()

