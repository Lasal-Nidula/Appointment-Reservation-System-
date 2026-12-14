"""Centralized API error envelope and exception handlers.

Every error returned by BookSync uses the same JSON shape:

    {
      "error": {
        "code": "not_found",
        "message": "Business not found",
        "details": null,
        "request_id": "..."
      }
    }
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base class for expected, domain-level application errors."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    code: str = "internal_error"
    message: str = "An unexpected error occurred"

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        details: Any = None,
    ) -> None:
        self.message = message or self.message
        self.code = code or self.code
        self.details = details
        super().__init__(self.message)


class BadRequestError(AppError):
    status_code = status.HTTP_400_BAD_REQUEST
    code = "bad_request"
    message = "The request could not be processed"


class AuthenticationError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    code = "authentication_required"
    message = "Authentication is required"


class PermissionDeniedError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    code = "permission_denied"
    message = "You do not have permission to perform this action"


class NotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    code = "not_found"
    message = "The requested resource was not found"


class ConflictError(AppError):
    status_code = status.HTTP_409_CONFLICT
    code = "conflict"
    message = "The request conflicts with the current state of the resource"


class RateLimitError(AppError):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    code = "rate_limited"
    message = "Too many requests; please retry later"


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "-")


def error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
    details: Any = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": jsonable_encoder(details),
                "request_id": get_request_id(request),
            }
        },
        headers=headers,
    )


_STATUS_CODE_MAP = {
    status.HTTP_400_BAD_REQUEST: ("bad_request", "The request could not be processed"),
    status.HTTP_401_UNAUTHORIZED: ("authentication_required", "Authentication is required"),
    status.HTTP_403_FORBIDDEN: ("permission_denied", "You do not have permission"),
    status.HTTP_404_NOT_FOUND: ("not_found", "The requested resource was not found"),
    status.HTTP_409_CONFLICT: ("conflict", "The resource already exists or conflicts"),
    status.HTTP_422_UNPROCESSABLE_ENTITY: ("validation_error", "Request validation failed"),
    status.HTTP_429_TOO_MANY_REQUESTS: ("rate_limited", "Too many requests"),
}


def register_exception_handlers(app: FastAPI) -> None:
    """Attach global handlers so modules never hand-roll error JSON."""

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return error_response(
            request,
            status_code=exc.status_code,
            code=exc.code,
            message=exc.message,
            details=exc.details,
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        default_code, default_message = _STATUS_CODE_MAP.get(
            exc.status_code, ("http_error", "Request failed")
        )
        details = exc.detail
        code = default_code
        message = default_message
        if isinstance(exc.detail, dict):
            code = str(exc.detail.get("code", default_code))
            message = str(exc.detail.get("message", default_message))
            details = exc.detail.get("details")
        elif isinstance(exc.detail, str) and exc.detail:
            message = exc.detail
        return error_response(
            request,
            status_code=exc.status_code,
            code=code,
            message=message,
            details=details,
            headers=dict(exc.headers or {}),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return error_response(
            request,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code="validation_error",
            message="Request validation failed",
            details=exc.errors(),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "Unhandled exception for %s %s", request.method, request.url.path, exc_info=exc
        )
        settings = get_settings()
        details = None
        message = "An unexpected error occurred. Please contact support with the request id."
        if settings.debug:
            details = {"exception": exc.__class__.__name__, "reason": str(exc)}
            message = str(exc) or message
        return error_response(
            request,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            code="internal_error",
            message=message,
            details=details,
        )
