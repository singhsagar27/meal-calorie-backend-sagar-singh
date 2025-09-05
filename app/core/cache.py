"""
Simple caching utilities for the application
"""
import time
import logging
from typing import Any, Optional, Dict

logger = logging.getLogger(__name__)


class SimpleCache:
    """Simple in-memory cache with TTL support"""
    
    def __init__(self):
        self._cache: Dict[str, Dict[str, Any]] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key not in self._cache:
            return None
        
        data = self._cache[key]
        if data.get('expires_at') and time.time() > data['expires_at']:
            del self._cache[key]
            return None
        
        return data.get('value')
    
    def set(self, key: str, value: Any, ttl_seconds: int = 300):
        """Set value in cache with TTL"""
        expires_at = time.time() + ttl_seconds
        self._cache[key] = {
            'value': value,
            'expires_at': expires_at
        }
    
    def delete(self, key: str):
        """Delete key from cache"""
        if key in self._cache:
            del self._cache[key]
    
    def clear(self):
        """Clear all cache entries"""
        self._cache.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            'total_entries': len(self._cache),
            'memory_usage_estimate': len(str(self._cache))
        }


class CacheManager:
    """Simple cache manager"""
    
    def __init__(self):
        self.cache = SimpleCache()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        return self.cache.get(key)
    
    def set(self, key: str, value: Any, ttl_seconds: int = 300):
        """Set value in cache"""
        self.cache.set(key, value, ttl_seconds)
    
    def delete(self, key: str):
        """Delete key from cache"""
        self.cache.delete(key)
    
    def invalidate_user_cache(self, user_id: int):
        """Invalidate all cache entries for a specific user"""
        keys_to_delete = []
        for key in self.cache._cache.keys():  # pylint: disable=protected-access
            if f"user_{user_id}" in key:
                keys_to_delete.append(key)
        
        for key in keys_to_delete:
            self.cache.delete(key)
        
        logger.info("Invalidated %d cache entries for user %d", len(keys_to_delete), user_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return self.cache.get_stats()
    
    def clear(self):
        """Clear all cache entries"""
        self.cache.clear()
        logger.info("Cache cleared")


# Global cache manager instance
cache_manager = CacheManager()