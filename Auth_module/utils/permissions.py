from rest_framework.permissions import BasePermission


class IsJobSeeker(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.user_type == 'job_seeker'
        )


class IsEmployee(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.user_type == 'employee'
        )