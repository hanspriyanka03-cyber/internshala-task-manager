import json
from typing import Any, Optional
import redis as redis_lib
from app.config import get_settings

settings = get_settings()

_redis_client: Optional[redis_lib.Redis] = None


def get_redis() -> redis_lib.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis_lib.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            decode_responses=True,
        )
    return _redis_client


def cache_get(key: str) -> Optional[Any]:
    try:
        data = get_redis().get(key)
        return json.loads(data) if data else None
    except Exception:
        return None


def cache_set(key: str, value: Any, ttl: int = 60) -> None:
    try:
        get_redis().set(key, json.dumps(value, default=str), ex=ttl)
    except Exception:
        pass


def cache_del(key: str) -> None:
    try:
        get_redis().delete(key)
    except Exception:
        pass


def cache_del_pattern(pattern: str) -> None:
    try:
        r = get_redis()
        keys = r.keys(pattern)
        if keys:
            r.delete(*keys)
    except Exception:
        pass
