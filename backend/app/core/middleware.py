"""
Custom middleware for logging and request tracking.
"""

import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from backend.app.utils.logger import get_logger

logger = get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log all incoming requests with timing information."""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration = (time.time() - start_time) * 1000  # ms

        # Log request details
        logger.info(
            f"{request.method} {request.url.path} "
            f"[{response.status_code}] {duration:.1f}ms"
        )

        # Add timing header
        response.headers["X-Process-Time"] = f"{duration:.1f}ms"

        return response
