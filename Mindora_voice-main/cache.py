"""
Caching and Performance Optimization
In-memory and Redis caching layers
"""

import json
import hashlib
import pickle
from typing import Any, Optional, Callable
from datetime import datetime, timedelta
from functools import wraps
from abc import ABC, abstractmethod

from config import config
from logger import logger


class CacheBackend(ABC):
    """Abstract cache backend"""
    
    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any, timeout: Optional[int] = None) -> bool:
        pass
    
    @abstractmethod
    def delete(self, key: str) -> bool:
        pass
    
    @abstractmethod
    def clear(self) -> bool:
        pass
    
    @abstractmethod
    def exists(self, key: str) -> bool:
        pass


class SimpleCache(CacheBackend):
    """Simple in-memory cache with TTL"""
    
    def __init__(self):
        self.cache = {}
        self.ttl = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key not in self.cache:
            return None
        
        # Check TTL
        if key in self.ttl:
            if datetime.utcnow() > self.ttl[key]:
                self.delete(key)
                return None
        
        return self.cache.get(key)
    
    def set(self, key: str, value: Any, timeout: Optional[int] = None) -> bool:
        """Set value in cache"""
        try:
            self.cache[key] = value
            
            if timeout:
                self.ttl[key] = datetime.utcnow() + timedelta(seconds=timeout)
            else:
                self.ttl[key] = datetime.utcnow() + timedelta(seconds=config.CACHE_DEFAULT_TIMEOUT)
            
            return True
        except Exception as e:
            logger.error(f"Cache set error: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Delete key from cache"""
        try:
            self.cache.pop(key, None)
            self.ttl.pop(key, None)
            return True
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
            return False
    
    def clear(self) -> bool:
        """Clear all cache"""
        try:
            self.cache.clear()
            self.ttl.clear()
            return True
        except Exception as e:
            logger.error(f"Cache clear error: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """Check if key exists"""
        return key in self.cache and self.get(key) is not None


class RedisCache(CacheBackend):
    """Redis-based cache (requires redis-py)"""
    
    def __init__(self):
        try:
            import redis
            self.redis_client = redis.from_url(config.CACHE_REDIS_URL)
            self.redis_client.ping()
            logger.info("Connected to Redis cache")
        except Exception as e:
            logger.warning(f"Redis cache unavailable, falling back to simple cache: {e}")
            self.redis_client = None
    
    def get(self, key: str) -> Optional[Any]:
        """Get from Redis"""
        try:
            if not self.redis_client:
                return None
            
            value = self.redis_client.get(key)
            if value:
                return pickle.loads(value)
            return None
        except Exception as e:
            logger.error(f"Redis get error: {e}")
            return None
    
    def set(self, key: str, value: Any, timeout: Optional[int] = None) -> bool:
        """Set in Redis"""
        try:
            if not self.redis_client:
                return False
            
            timeout = timeout or config.CACHE_DEFAULT_TIMEOUT
            self.redis_client.setex(key, timeout, pickle.dumps(value))
            return True
        except Exception as e:
            logger.error(f"Redis set error: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Delete from Redis"""
        try:
            if not self.redis_client:
                return False
            
            self.redis_client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Redis delete error: {e}")
            return False
    
    def clear(self) -> bool:
        """Clear all Redis"""
        try:
            if not self.redis_client:
                return False
            
            self.redis_client.flushdb()
            return True
        except Exception as e:
            logger.error(f"Redis clear error: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """Check if key exists in Redis"""
        try:
            if not self.redis_client:
                return False
            
            return self.redis_client.exists(key) > 0
        except Exception as e:
            logger.error(f"Redis exists error: {e}")
            return False


class CacheManager:
    """Cache manager with fallback support"""
    
    def __init__(self):
        if config.CACHE_TYPE == "redis":
            self.cache = RedisCache()
            # Fallback to simple cache if Redis is unavailable
            if not self.cache.redis_client:
                self.cache = SimpleCache()
        else:
            self.cache = SimpleCache()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value"""
        return self.cache.get(key)
    
    def set(self, key: str, value: Any, timeout: Optional[int] = None) -> bool:
        """Set value"""
        return self.cache.set(key, value, timeout)
    
    def delete(self, key: str) -> bool:
        """Delete key"""
        return self.cache.delete(key)
    
    def clear(self) -> bool:
        """Clear cache"""
        return self.cache.clear()
    
    def exists(self, key: str) -> bool:
        """Check existence"""
        return self.cache.exists(key)
    
    @staticmethod
    def generate_key(*args) -> str:
        """Generate cache key from arguments"""
        key_str = "|".join(str(arg) for arg in args)
        return hashlib.md5(key_str.encode()).hexdigest()


class CacheDecorator:
    """Decorator for caching function results"""
    
    @staticmethod
    def cached(timeout: Optional[int] = None, key_fn: Optional[Callable] = None):
        """Cache function result decorator"""
        def decorator(f):
            @wraps(f)
            def wrapper(*args, **kwargs):
                # Generate cache key
                if key_fn:
                    cache_key = key_fn(*args, **kwargs)
                else:
                    cache_key = CacheManager.generate_key(f.__name__, args, json.dumps(kwargs, default=str))
                
                # Try to get from cache
                cached_value = cache_manager.get(cache_key)
                if cached_value is not None:
                    logger.debug(f"Cache hit for {cache_key}")
                    return cached_value
                
                # Execute function
                result = f(*args, **kwargs)
                
                # Store in cache
                cache_manager.set(cache_key, result, timeout or config.CACHE_DEFAULT_TIMEOUT)
                
                return result
            
            return wrapper
        return decorator


class PerformanceMonitor:
    """Monitor and optimize performance"""
    
    def __init__(self):
        self.slow_queries = []
        self.slow_threshold_ms = 1000
    
    @staticmethod
    def measure_execution_time(f):
        """Measure execution time decorator"""
        @wraps(f)
        def wrapper(*args, **kwargs):
            import time
            start = time.time()
            result = f(*args, **kwargs)
            duration_ms = (time.time() - start) * 1000
            
            logger.debug(f"{f.__name__} executed in {duration_ms:.2f}ms")
            return result
        
        return wrapper
    
    def record_slow_query(self, query: str, duration_ms: float):
        """Record slow query"""
        if duration_ms > self.slow_threshold_ms:
            self.slow_queries.append({
                "query": query,
                "duration_ms": duration_ms,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # Keep only last 100
            if len(self.slow_queries) > 100:
                self.slow_queries = self.slow_queries[-100:]
    
    def get_slow_queries(self):
        """Get recorded slow queries"""
        return self.slow_queries


# Global cache instance
cache_manager = CacheManager()
performance_monitor = PerformanceMonitor()
