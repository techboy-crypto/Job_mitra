
import logging

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):

    # Let DRF handle standard exceptions first
    response = exception_handler(exc, context)

    # Handle unexpected server errors
    if response is None:

        logger.exception(
            "Unhandled API exception",
            exc_info=(type(exc), exc, exc.__traceback__)
        )

        return Response({
            "success": False,
            "message": "Internal server error",
            "errors": None
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # Default error information
    errors = response.data
    message = "Something went wrong"

    # Validation errors
    if response.status_code == 400:
        message = "Validation failed"

    # Authentication errors
    elif response.status_code == 401:
        message = "Authentication failed"

    # Permission errors
    elif response.status_code == 403:
        message = "Permission denied"

    # Not found errors
    elif response.status_code == 404:
        message = "Resource not found"

    # Server errors
    elif response.status_code >= 500:
        message = "Internal server error"
        errors = None

    # Extract DRF error message where available
    if isinstance(response.data, dict):
        detail = response.data.get('detail')

        if detail:
            message = str(detail)

    elif isinstance(response.data, str):
        message = response.data

    # Standard response format
    custom_response = Response({
        "success": False,
        "message": message,
        "errors": errors
    }, status=response.status_code)

    # Preserve important HTTP headers
    for key, value in response.items():
        custom_response[key] = value

    return custom_response
