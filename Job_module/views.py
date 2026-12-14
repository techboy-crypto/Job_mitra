from decimal import Decimal, InvalidOperation
from django.db.models import Q
from rest_framework import filters, generics, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated

from Auth_module.utils.permissions import IsEmployee, IsJobSeeker
from Auth_module.utils.responses import APIResponse
from .models import Job
from .serializers import (
    CandidateDashboardSerializer,
    EmployerDashboardSerializer,
    JobCreateSerializer,
    JobListSerializer,
    JobUpdateSerializer,
)
from .utils.permissions import IsJobOwner


class JobPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 50


def _split_csv_params(request, *keys):
    values = []
    for key in keys:
        for raw in request.query_params.getlist(key):
            for part in raw.split(','):
                cleaned = part.strip()
                if cleaned:
                    values.append(cleaned)
    return values


def _parse_int_param(value):
    if value is None or str(value).strip() == '':
        return None
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def _parse_decimal_param(value):
    if value is None or str(value).strip() == '':
        return None
    try:
        return Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None


class PublicJobListView(generics.ListAPIView):
    """
    GET /jobs/
    Public unauthenticated generic ListAPIView returning published jobs
    with search, filtering, ordering, and pagination.
    """

    serializer_class = JobListSerializer
    authentication_classes = []
    permission_classes = [AllowAny]
    pagination_class = JobPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = [
        'title',
        'description',
        'city',
        'state',
        'country',
        'employee__company_name',
    ]
    ordering_fields = [
        'created_at',
        'salary_min',
        'salary_max',
        'experience_min',
        'is_featured',
    ]
    ordering = ['-is_featured', '-created_at']

    def get_queryset(self):
        queryset = Job.objects.filter(status='published').select_related(
            'employee'
        )
        params = self.request.query_params

        q = (params.get('q') or '').strip()
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q)
                | Q(description__icontains=q)
                | Q(city__icontains=q)
                | Q(state__icontains=q)
                | Q(employee__company_name__icontains=q)
                | Q(skills__icontains=q)
            )

        location = (params.get('location') or '').strip()
        if location and location.lower() != 'all locations':
            queryset = queryset.filter(
                Q(city__icontains=location)
                | Q(state__icontains=location)
                | Q(country__icontains=location)
                | Q(work_mode__iexact=location.replace('-', ''))
            )

        cities = _split_csv_params(self.request, 'city')
        if cities:
            city_query = Q()
            for city in cities:
                city_query |= Q(city__icontains=city)
            queryset = queryset.filter(city_query)

        state = (params.get('state') or '').strip()
        if state:
            queryset = queryset.filter(state__icontains=state)

        country = (params.get('country') or '').strip()
        if country:
            queryset = queryset.filter(country__icontains=country)

        company = (params.get('company') or params.get('company_name') or '').strip()
        if company:
            queryset = queryset.filter(employee__company_name__icontains=company)

        raw_job_types = _split_csv_params(self.request, 'job_type', 'job_types')
        if raw_job_types:
            normalized_types = [
                val.lower().replace('-', '_').replace(' ', '_')
                for val in raw_job_types
            ]
            queryset = queryset.filter(job_type__in=normalized_types)

        raw_work_modes = _split_csv_params(
            self.request, 'work_mode', 'work_modes'
        )
        if raw_work_modes:
            normalized_modes = [
                val.lower().replace('-', '').replace(' ', '')
                for val in raw_work_modes
            ]
            queryset = queryset.filter(work_mode__in=normalized_modes)

        skills = _split_csv_params(self.request, 'skills', 'skill')
        if skills:
            skill_query = Q()
            for skill in skills:
                skill_query |= Q(skills__icontains=skill)
            queryset = queryset.filter(skill_query)

        fresher = (params.get('fresher') or params.get('fresher_only') or '').strip().lower()
        if fresher in ('true', '1', 'yes'):
            queryset = queryset.filter(experience_min__lte=1)

        experience = _parse_int_param(params.get('experience'))
        if experience is not None:
            queryset = queryset.filter(
                experience_min__lte=experience,
                experience_max__gte=experience,
            )

        exp_min = _parse_int_param(params.get('experience_min'))
        if exp_min is not None:
            queryset = queryset.filter(experience_min__gte=exp_min)

        exp_max = _parse_int_param(params.get('experience_max'))
        if exp_max is not None:
            queryset = queryset.filter(experience_max__lte=exp_max)

        sal_min = _parse_decimal_param(params.get('salary_min'))
        if sal_min is not None:
            queryset = queryset.filter(
                Q(salary_max__gte=sal_min) | Q(salary_min__gte=sal_min)
            )

        sal_max = _parse_decimal_param(params.get('salary_max'))
        if sal_max is not None:
            queryset = queryset.filter(
                Q(salary_min__lte=sal_max) | Q(salary_max__lte=sal_max)
            )

        featured = (params.get('is_featured') or '').strip().lower()
        if featured in ('true', '1', 'yes'):
            queryset = queryset.filter(is_featured=True)

        return queryset

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        if 'ordering' not in self.request.query_params:
            sort = (self.request.query_params.get('sort') or '').strip().lower()
            sort_map = {
                'recent': ('-created_at',),
                'featured': ('-is_featured', '-created_at'),
                'salary_desc': ('-salary_max', '-created_at'),
                'salary_asc': ('salary_min', '-created_at'),
            }
            if sort in sort_map:
                queryset = queryset.order_by(*sort_map[sort])
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            paginated = self.get_paginated_response(serializer.data)
            return APIResponse.success(
                message="Jobs fetched successfully",
                data=paginated.data,
                status_code=status.HTTP_200_OK,
            )

        serializer = self.get_serializer(queryset, many=True)
        return APIResponse.success(
            message="Jobs fetched successfully",
            data={
                "count": len(serializer.data),
                "next": None,
                "previous": None,
                "results": serializer.data,
            },
            status_code=status.HTTP_200_OK,
        )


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
