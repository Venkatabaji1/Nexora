import logging
import json
from typing import Optional, Any
import redis
from app.config.settings import settings

logger = logging.getLogger("product_service.redis")

_redis_client: Optional[redis.Redis] = None


def get_redis_client() -> Optional[redis.Redis]:
    global _redis_client
    if _redis_client is None:
        try:
            _redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                decode_responses=True,
                socket_timeout=3,
                socket_connect_timeout=3,
                retry_on_timeout=True,
            )
            _redis_client.ping()
            logger.info("Redis connection established successfully for Product Service.")
        except Exception as e:
            logger.warning(f"Redis unavailable ({e}). Continuing with cache bypass.")
            _redis_client = None
    return _redis_client


class ProductCacheManager:
    """Manages Redis caching for product listings, detail views, and categories."""

    @staticmethod
    def get(key: str) -> Optional[Any]:
        client = get_redis_client()
        if not client:
            return None
        try:
            val = client.get(key)
            return json.loads(val) if val else None
        except Exception as e:
            logger.error(f"Cache get error for key '{key}': {e}")
            return None

    @staticmethod
    def set(key: str, value: Any, ttl_seconds: int = 300) -> bool:
        client = get_redis_client()
        if not client:
            return False
        try:
            client.setex(key, ttl_seconds, json.dumps(value, default=str))
            return True
        except Exception as e:
            logger.error(f"Cache set error for key '{key}': {e}")
            return False

    @staticmethod
    def invalidate_product(product_id: str):
        """Invalidate single product cache and generic listings cache."""
        client = get_redis_client()
        if not client:
            return
        try:
            # Delete direct product key
            client.delete(f"cache:product:{product_id}")
            # Scan and delete catalog query caches
            cursor = 0
            while True:
                cursor, keys = client.scan(cursor=cursor, match="cache:products:*", count=100)
                if keys:
                    client.delete(*keys)
                if cursor == 0:
                    break
            logger.info(f"Invalidated cache for product {product_id} and related query lists.")
        except Exception as e:
            logger.error(f"Cache invalidation error: {e}")

    @staticmethod
    def invalidate_categories():
        """Invalidate category cache."""
        client = get_redis_client()
        if not client:
            return
        try:
            client.delete("cache:categories:all")
            logger.info("Invalidated categories cache.")
        except Exception as e:
            logger.error(f"Categories cache invalidation error: {e}")
