import logging
import json
from typing import Optional, Any
import redis
from app.config.settings import settings

logger = logging.getLogger("auth_service.redis")

_redis_client: Optional[redis.Redis] = None


def get_redis_client() -> Optional[redis.Redis]:
    """Retrieve or initialize singleton Redis client with connection pooling."""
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
            logger.info("Redis connection established successfully.")
        except Exception as e:
            logger.warning(f"Redis is currently unavailable ({e}). Continuing with degraded session caching.")
            _redis_client = None
    return _redis_client


class RedisSessionManager:
    """Manages active user sessions, token blacklists, and refresh tokens."""

    @staticmethod
    def set_session(user_id: str, session_data: dict, ttl_seconds: int = 3600) -> bool:
        client = get_redis_client()
        if not client:
            return False
        try:
            key = f"session:{user_id}"
            client.setex(key, ttl_seconds, json.dumps(session_data))
            return True
        except Exception as e:
            logger.error(f"Error setting session in Redis: {e}")
            return False

    @staticmethod
    def get_session(user_id: str) -> Optional[dict]:
        client = get_redis_client()
        if not client:
            return None
        try:
            key = f"session:{user_id}"
            data = client.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.error(f"Error getting session from Redis: {e}")
            return None

    @staticmethod
    def delete_session(user_id: str) -> bool:
        client = get_redis_client()
        if not client:
            return False
        try:
            key = f"session:{user_id}"
            client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting session from Redis: {e}")
            return False

    @staticmethod
    def blacklist_token(jti: str, ttl_seconds: int) -> bool:
        """Blacklist a JWT token ID until its expiration."""
        client = get_redis_client()
        if not client:
            return False
        try:
            key = f"blacklist:{jti}"
            client.setex(key, ttl_seconds, "true")
            return True
        except Exception as e:
            logger.error(f"Error blacklisting token in Redis: {e}")
            return False

    @staticmethod
    def is_token_blacklisted(jti: str) -> bool:
        client = get_redis_client()
        if not client:
            return False
        try:
            key = f"blacklist:{jti}"
            return client.exists(key) == 1
        except Exception as e:
            logger.error(f"Error checking token blacklist in Redis: {e}")
            return False
