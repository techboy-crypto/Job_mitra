
from rest_framework.response import Response


class APIResponse:

    @staticmethod
    def success(
        message="Success",
        data=None,
        status_code=200
    ):
        response_data = {
            "success": True,
            "message": message,
            "data": data
        }

        return Response(
            response_data,
            status=status_code
        )

    @staticmethod
    def error(
        message="Something went wrong",
        errors=None,
        status_code=400
    ):
        response_data = {
            "success": False,
            "message": message,
            "errors": errors
        }

        return Response(
            response_data,
            status=status_code
        )
