from django.urls import path

from .views import (
    CandidateDashboardView,
    EmployerDashboardView,
    JobCreateView,
    JobUpdateDeleteView,
    PublicJobListView,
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
        'jobs/',
        PublicJobListView.as_view(),
        name='public-job-list'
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
