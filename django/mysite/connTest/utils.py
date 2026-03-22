"""Utility functions for API responses and common operations."""
from django.http import JsonResponse
from typing import Any, Optional, Dict


def api_response(
    data: Any = None,
    success: bool = True,
    error: Optional[str] = None,
    meta: Optional[Dict] = None,
    status: int = 200
) -> JsonResponse:
    """Create standardized API response envelope.

    Response format:
    {
        "success": boolean,
        "data": any,
        "error": string|null,
        "meta": object
    }

    Args:
        data: Response payload data
        success: Whether the request was successful
        error: Error message if not successful
        meta: Additional metadata (pagination, etc.)
        status: HTTP status code

    Returns:
        JsonResponse with standardized envelope format
    """
    response = {
        "success": success,
        "data": data,
        "error": error,
        "meta": meta or {}
    }
    return JsonResponse(response, status=status, json_dumps_params={'ensure_ascii': False})


def api_error(message: str, status: int = 400, meta: Optional[Dict] = None) -> JsonResponse:
    """Create error response.

    Args:
        message: Error message string
        status: HTTP status code (default 400)
        meta: Optional metadata

    Returns:
        JsonResponse with error envelope
    """
    return api_response(success=False, error=message, meta=meta, status=status)


def paginated_response(
    data: list,
    page: int,
    limit: int,
    total: int,
    status: int = 200
) -> JsonResponse:
    """Create paginated API response.

    Args:
        data: List of items for current page
        page: Current page number (1-indexed)
        limit: Items per page
        total: Total number of items
        status: HTTP status code

    Returns:
        JsonResponse with pagination metadata
    """
    meta = {
        "page": page,
        "limit": limit,
        "total": total,
        "pages": (total + limit - 1) // limit  # Ceiling division
    }
    return api_response(data=data, meta=meta, status=status)
