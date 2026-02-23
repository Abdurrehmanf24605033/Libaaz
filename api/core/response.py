"""
Unified API response format for Libaaz.
All API responses follow a consistent envelope structure for clients.
"""
from rest_framework.response import Response


def api_success(data=None, message=None, status=200):
    """
    Standard success response.
    {
        "success": true,
        "data": { ... },
        "message": "Optional"
    }
    """
    payload = {"success": True}
    if data is not None:
        payload["data"] = data
    if message:
        payload["message"] = message
    return Response(payload, status=status)


def api_error(code="ERROR", message="An error occurred", details=None, status=400):
    """
    Standard error response.
    {
        "success": false,
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Human message",
            "details": { "field": ["error"] }
        }
    }
    """
    error = {"code": code, "message": str(message)}
    if details is not None:
        error["details"] = details
    return Response(
        {"success": False, "error": error},
        status=status,
    )
