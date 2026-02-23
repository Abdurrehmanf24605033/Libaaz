"""
Custom API exception handlers.
Maps Django/DRF exceptions to unified error response format.
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def api_exception_handler(exc, context):
    """
    Custom exception handler that returns our standard error envelope.
    """
    response = exception_handler(exc, context)

    if response is not None:
        detail = response.data
        if isinstance(detail, dict):
            msg = detail.get("detail", "Validation error")
            err_details = detail
        else:
            msg = str(detail) if detail else "An error occurred"
            err_details = {"detail": detail} if detail else None

        if isinstance(msg, list):
            msg = msg[0] if msg else "Error"

        return Response(
            {
                "success": False,
                "error": {
                    "code": _code_from_status(response.status_code),
                    "message": str(msg),
                    "details": err_details,
                },
            },
            status=response.status_code,
        )

    # Unhandled exception — return 500 in our format
    from django.conf import settings
    return Response(
        {
            "success": False,
            "error": {
                "code": "SERVER_ERROR",
                "message": "An unexpected error occurred." if settings.DEBUG else "Internal server error.",
                "details": {"type": type(exc).__name__, "message": str(exc)} if settings.DEBUG else None,
            },
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def _code_from_status(status_code):
    """Map HTTP status to error code string."""
    if status_code == 400:
        return "BAD_REQUEST"
    if status_code == 401:
        return "UNAUTHORIZED"
    if status_code == 403:
        return "FORBIDDEN"
    if status_code == 404:
        return "NOT_FOUND"
    if status_code == 405:
        return "METHOD_NOT_ALLOWED"
    if status_code == 429:
        return "RATE_LIMITED"
    if status_code >= 500:
        return "SERVER_ERROR"
    return "ERROR"
