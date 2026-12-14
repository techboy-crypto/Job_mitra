from django.urls import path

from .views import (
    CandidateDashboardView,
    EmployerDashboardView,
    JobCreateView,
    JobUpdateDeleteView,
)

urlpatterns = [
    path(
        'dashboard/candidate/',
        CandidateDashboardView.as_view(),
        name='candidate-dashboard'
    ),
    path(
        'dashboard/employer/',
        EmployerDashboardView.as_view(),
        name='employer-dashboard'
    ),
    path(
        'jobs/create/',
        JobCreateView.as_view(),
        name='job-create'
    ),
    path(
        'jobs/<uuid:pk>/',
        JobUpdateDeleteView.as_view(),
        name='job-detail-manage'
    ),
]