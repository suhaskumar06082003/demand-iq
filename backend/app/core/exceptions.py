"""DemandIQ custom exceptions and FastAPI exception handlers."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


# ---------------------------------------------------------------------------
# Custom exception hierarchy
# ---------------------------------------------------------------------------

class DemandIQError(Exception):
    """Base exception for all DemandIQ application errors."""

    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(DemandIQError):
    """Resource not found (HTTP 404)."""

    def __init__(self, resource: str, identifier=None):
        msg = f"{resource} not found"
        if identifier is not None:
            msg = f"{resource} '{identifier}' not found"
        super().__init__(msg, 404)


class AuthenticationError(DemandIQError):
    """Authentication failed (HTTP 401)."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, 401)


class AuthorizationError(DemandIQError):
    """Insufficient permissions (HTTP 403)."""

    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message, 403)


class DuplicateError(DemandIQError):
    """Duplicate resource (HTTP 409)."""

    def __init__(self, resource: str, field: str = None):
        msg = f"{resource} already exists"
        if field:
            msg = f"{resource} with this {field} already exists"
        super().__init__(msg, 409)


class ExternalServiceError(DemandIQError):
    """Upstream / external service failure (HTTP 502)."""

    def __init__(self, service: str, message: str):
        super().__init__(f"External service '{service}' error: {message}", 502)


class ValidationError(DemandIQError):
    """Input validation failure (HTTP 422)."""

    def __init__(self, field: str, message: str):
        super().__init__(f"Validation error on field '{field}': {message}", 422)


# ---------------------------------------------------------------------------
# Handler registration
# ---------------------------------------------------------------------------

def register_exception_handlers(app: FastAPI) -> None:
    """Attach all DemandIQ exception handlers to a FastAPI application instance."""

    @app.exception_handler(DemandIQError)
    async def demandiq_error_handler(request: Request, exc: DemandIQError):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.__class__.__name__,
                "message": exc.message,
                "success": False,
            },
        )

    @app.exception_handler(404)
    async def not_found_handler(request: Request, exc):
        return JSONResponse(
            status_code=404,
            content={
                "error": "NotFound",
                "message": f"Route {request.url.path} not found",
                "success": False,
            },
        )

    @app.exception_handler(500)
    async def internal_error_handler(request: Request, exc):
        return JSONResponse(
            status_code=500,
            content={
                "error": "InternalServerError",
                "message": "An unexpected error occurred. Please try again later.",
                "success": False,
            },
        )
