
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    JobSeekerRegisterView,
    EmployeeRegisterView,
    LoginView, ProfileView,
    ForgotPasswordView,
    VerifyOTPView, GoogleLoginView
)

urlpatterns = [

    # Registration
    path(
        'register/job-seeker/',
        JobSeekerRegisterView.as_view(),
        name='job-seeker-register'
    ),
    path(
        'register/employee/',
        EmployeeRegisterView.as_view(),
        name='employee-register'
    ),

    # Login
    path(
        'login/',
        LoginView.as_view(),
        name='login'
    ),

    # JWT Refresh
    path(
        'token/refresh/',
        TokenRefreshView.as_view(),
        name='token-refresh'
    ),
    path(
        'profile/',
        ProfileView.as_view(),
        name='profile'
    ),
    path(
        'forgot-password/',
        ForgotPasswordView.as_view(),
        name='forgot-password'
    ),

    path(
        'verify-otp/',
        VerifyOTPView.as_view(),
        name='verify-otp'
    ),

    path(
        'google/',
        GoogleLoginView.as_view(),
        name='google-login'
    ),

]


