"""Logger middleware for FastAPI/Starlette.

Improvements:
- measure and log request durations
- use the logging module (configurable by the application)
"""

import logging
import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

# Do not call basicConfig here; the application or entrypoint should configure logging.
logger = logging.getLogger("quiz_match_game")


class LoggerMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        logger.info(f"Request start: {request.method} {request.url}")
        response = None
        try:
            response = await call_next(request)
            return response
        except Exception:
            # Log the exception and re-raise so the framework can handle it.
            logger.exception("Unhandled exception during request")
            raise
        finally:
            elapsed = (time.perf_counter() - start) * 1000.0
            status = getattr(response, "status_code", "N/A")
            logger.info(
                f"Request finished: {request.method} {request.url} -> {status} in {elapsed:.2f}ms"
            )


def log_request(request: Request):
    logger.info(f"Request: {request.method} {request.url}")


def log_response(response):
    logger.info(f"Response: {response.status_code}")


def log_error(error):
    logger.error(f"Error: {str(error)}")
