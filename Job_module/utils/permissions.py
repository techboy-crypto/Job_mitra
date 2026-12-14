from rest_framework.permissions import BasePermission, SAFE_METHODS
from Auth_module.models import Employee



class IsEmployee(BasePermission):
    """
    Allows access only to authenticated Employee accounts.
    """

    message = "Only registered employees can perform this action."

    def has_permission(self, request, view):

        if not request.user or not request.user.is_authenticated:
            return False

        return request.user.user_type == 'employee'

class IsVerifiedEmployee(BasePermission):

    message = "Your employer account must be verified to post jobs."

    def has_permission(self, request, view):

        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.user_type != 'employee':
            return False

        return Employee.objects.filter(
            user=request.user,
            is_verified=True
        ).exists()

class IsJobSeeker(BasePermission):
    """
    Allows access only to authenticated Job Seeker accounts.
    """

    message = "Only job seekers can perform this action."

    def has_permission(self, request, view):

        if not request.user or not request.user.is_authenticated:
            return False

        return request.user.user_type == 'job_seeker'


class IsJobOwner(BasePermission):
    """
    Allows an employee to update or delete only their own jobs.
    """

    message = "You do not have permission to modify this job."

    def has_object_permission(self, request, view, obj):

        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.user_type != 'employee':
            return False

        return obj.employee.user_id == request.user.id


class IsEmployeeOrReadOnly(BasePermission):
    """
    Allows anyone to view jobs.
    Only authenticated employees can create jobs.
    Object ownership is checked separately for modifications.
    """

    def has_permission(self, request, view):

        if request.method in SAFE_METHODS:
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        return request.user.user_type == 'employee'
