import logging
import json
import time
from typing import Optional, Any
import redis
from app.config.settings import settings

logger = logging.getLogger("product_service.redis")

_redis_client: Optional[redis.Redis] = None
_redis_available: bool = False
_last_check_time: float = 0.0
_has_logged_status: bool = False
CHECK_INTERVAL_SECONDS = 300.0  # Retry check once every 5 minutes if offline


def get_redis_client() -> Optional[redis.Redis]:
    global _redis_client, _redis_available, _last_check_time, _has_logged_status
    now = time.time()

    # If already verified available, return client
    if _redis_available and _redis_client is not None:
        return _redis_client

    # If offline and within cooldown, bypass immediately without latency
    if not _redis_available and (now - _last_check_time) < CHECK_INTERVAL_SECONDS and _last_check_time > 0:
        return None

    _last_check_time = now
    try:
        client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            decode_responses=True,
            socket_timeout=0.5,
            socket_connect_timeout=0.5,
        )
        client.ping()
        _redis_client = client
        _redis_available = True
        logger.info("Redis connection established successfully for Product Service.")
        return _redis_client
    except Exception:
        _redis_available = False
        _redis_client = None
        if not _has_logged_status:
            logger.info("Redis cache is offline locally. Continuing seamlessly with direct MongoDB Atlas queries.")
            _has_logged_status = True
        return None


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
        except Exception:
            return None

    @staticmethod
    def set(key: str, value: Any, ttl_seconds: int = 300) -> bool:
        client = get_redis_client()
        if not client:
            return False
        try:
            client.setex(key, ttl_seconds, json.dumps(value, default=str))
            return True
        except Exception:
            return False

    @staticmethod
    def invalidate_product(product_id: str):
        """Invalidate single product cache and generic listings cache."""
        client = get_redis_client()
        if not client:
            return
        try:
            client.delete(f"cache:product:{product_id}")
            cursor = 0
            while True:
                cursor, keys = client.scan(cursor=cursor, match="cache:products:*", count=100)
                if keys:
                    client.delete(*keys)
                if cursor == 0:
                    break
        except Exception:
            pass

    @staticmethod
    def invalidate_categories():
        """Invalidate category cache."""
        client = get_redis_client()
        if not client:
            return
        try:
            client.delete("cache:categories:all")
        except Exception:
            pass
