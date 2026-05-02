"""DemandIQ custom Starlette/FastAPI middleware."""
import time
import uuid
import logging
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("demandiq")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log every HTTP request with method, path, status code and elapsed time."""

    async def dispatch(self, request: Request, call_next):
        start = time.time()
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4())[:8])

        try:
            response = await call_next(request)
        except Exception as exc:
            elapsed = (time.time() - start) * 1000
            logger.error(
                f"[{request_id}] {request.method} {request.url.path} → 500 ({elapsed:.1f}ms) — {exc}"
            )
            raise

        elapsed = (time.time() - start) * 1000
        logger.info(
            f"[{request_id}] {request.method} {request.url.path} → {response.status_code} ({elapsed:.1f}ms)"
        )
        return response


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Attach a unique X-Request-ID header to every response."""

    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple in-memory sliding-window rate limiter per client IP.

    Not suitable for multi-process deployments — use Redis-backed rate
    limiting (e.g. slowapi) for production horizontal scaling.
    """

    def __init__(self, app, max_requests: int = 60, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: dict[str, list[datetime]] = defaultdict(list)

    async def dispatch(self, request: Request, call_next):
        # Skip rate-limiting for health-check endpoint
        if request.url.path in {"/", "/health", "/api/v1/health"}:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=self.window_seconds)

        # Remove timestamps outside the current window
        self._requests[client_ip] = [
            t for t in self._requests[client_ip] if t > window_start
        ]

        if len(self._requests[client_ip]) >= self.max_requests:
            logger.warning(f"Rate limit exceeded for {client_ip}")
            return JSONResponse(
                status_code=429,
                content={
                    "error": "RateLimitExceeded",
                    "message": "Too many requests. Please slow down.",
                    "success": False,
                },
            )

        self._requests[client_ip].append(now)
        return await call_next(request)
