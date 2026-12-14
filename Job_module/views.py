from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated

from Auth_module.utils.permissions import IsEmployee, IsJobSeeker
from Auth_module.utils.responses import APIResponse
from .models import Job
from .serializers import (
    CandidateDashboardSerializer,
    EmployerDashboardSerializer,
    JobCreateSerializer,
    JobUpdateSerializer,
)
from .utils.permissions import IsJobOwner


class JobCreateView(generics.CreateAPIView):
    serializer_class = JobCreateSerializer
    permission_classes = [IsAuthenticated, IsEmployee]

    def perform_create(self, serializer):
        serializer.save(employee=self.request.user.employee_profile)


class JobUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = JobUpdateSerializer
    permission_classes = [IsAuthenticated, IsJobOwner]

    def get_queryset(self):
        return Job.objects.filter(employee__user=self.request.user)


class CandidateDashboardView(generics.RetrieveAPIView):
    """
    GET /dashboard/candidate/
    Returns KPI metrics, profile completion, recent applications,
    upcoming interviews, and recommended published jobs for the signed-in Job Seeker.
    """
    serializer_class = CandidateDashboardSerializer
    permission_classes = [IsAuthenticated, IsJobSeeker]

    def get_object(self):
        return self.request.user

    def retrieve(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object())
        return APIResponse.success(
            message="Candidate dashboard fetched successfully",
            data=serializer.data,
            status_code=status.HTTP_200_OK,
        )


class EmployerDashboardView(generics.RetrieveAPIView):
    """
    GET /dashboard/employer/
    Returns company identity, recruiting KPIs, active jobs with applicant counts,
    recent applicants, and scheduled interviews for the signed-in Employee/Employer.
    """
    serializer_class = EmployerDashboardSerializer
    permission_classes = [IsAuthenticated, IsEmployee]

    def get_object(self):
        return getattr(self.request.user, 'employee_profile', None)

    def retrieve(self, request, *args, **kwargs):
        employee = self.get_object()
        if not employee:
            return APIResponse.error(
                message="Employee company profile not found.",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        serializer = self.get_serializer(employee)
        return APIResponse.success(
            message="Employer dashboard fetched successfully",
            data=serializer.data,
            status_code=status.HTTP_200_OK,
        )
