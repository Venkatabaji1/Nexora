import logging
import json
import time
from typing import Optional, Any
import redis
from app.config.settings import settings

logger = logging.getLogger("auth_service.redis")

_redis_client: Optional[redis.Redis] = None
_redis_available: bool = False
_last_check_time: float = 0.0
_has_logged_status: bool = False
CHECK_INTERVAL_SECONDS = 300.0  # Retry check once every 5 minutes if offline


def get_redis_client() -> Optional[redis.Redis]:
    """Retrieve or initialize singleton Redis client with connection pooling."""
    global _redis_client, _redis_available, _last_check_time, _has_logged_status
    now = time.time()

    if _redis_available and _redis_client is not None:
        return _redis_client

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
        logger.info("Redis connection established successfully for Auth Service.")
        return _redis_client
    except Exception:
        _redis_available = False
        _redis_client = None
        if not _has_logged_status:
            logger.info("Redis is offline locally. Continuing seamlessly with direct MongoDB Atlas token management.")
            _has_logged_status = True
        return None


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
        except Exception:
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
        except Exception:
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
        except Exception:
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
        except Exception:
            return False

    @staticmethod
    def is_token_blacklisted(jti: str) -> bool:
        client = get_redis_client()
        if not client:
            return False
        try:
            key = f"blacklist:{jti}"
            return client.exists(key) == 1
        except Exception:
            return False
