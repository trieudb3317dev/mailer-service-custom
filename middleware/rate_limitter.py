"""Simple Redis-backed rate limiting middleware."""

from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

try:
    from config import settings
except Exception:
    # If the project doesn't provide config.settings yet, provide defaults to avoid import errors during import time.
    class settings:
        redis_host = "localhost"
        redis_port = 6379
        redis_db = 0
        redis_password = None


_redis = None
_redis_client = None


def _get_redis_client():
    """Lazily create a redis client. Return None if redis library or connection fails.

    Creating the client at import time can cause DNS/connect delays during startup,
    so do this lazily on first request.
    """
    global _redis, _redis_client
    if _redis_client is not None:
        return _redis_client

    try:
        import redis as _r

        _redis = _r
        _redis_client = _redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=settings.redis_db,
            password=settings.redis_password,
            socket_connect_timeout=1,  # short timeout to avoid long blocking
            socket_timeout=1,
        )
        return _redis_client
    except Exception:
        # Fail-open: remember that redis isn't available and return None.
        _redis = None
        _redis_client = None
        return None


class RateLimitingMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        endpoint = request.url.path
        key = f"rate_limit:{client_ip}:{endpoint}"

        # Lazy-get the redis client for this request (short-circuits if unavailable)
        client = _get_redis_client()
        if not client:
            # Fail-open: proceed without rate limiting if Redis isn't available.
            return await call_next(request)

        try:
            count = client.incr(key)
            if count == 1:
                client.expire(key, 3600)
        except Exception:
            # If Redis is unavailable at runtime, allow requests rather than crash.
            return await call_next(request)

        if count > 1000:
            raise HTTPException(status_code=429, detail="Too many requests")

        response = await call_next(request)
        return response


def _get_client_ip(request: Request) -> str:
    x_forwarded_for = request.headers.get("X-Forwarded-For")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _get_rate_limit_key(client_ip: str, endpoint: str) -> str:
    return f"rate_limit:{client_ip}:{endpoint}"


def rate_limit_exceeded(client_ip: str, endpoint: str) -> bool:
    client = _get_redis_client()
    if not client:
        return False
    key = _get_rate_limit_key(client_ip, endpoint)
    try:
        count = client.incr(key)
        if count == 1:
            client.expire(key, 3600)
        return count > 1000
    except Exception:
        return False
