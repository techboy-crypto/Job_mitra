import uuid
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .utils.responses import APIResponse
from .serializers import (
    JobSeekerRegisterSerializer,
    EmployeeRegisterSerializer,
    LoginSerializer,
    UserSerializer, ProfileSerializer, GoogleLoginSerializer
)
import secrets
from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone
from django.db import transaction

from .models import User, PasswordResetOTP,Employee
from .serializers import (
    ForgotPasswordSerializer,
    VerifyOTPSerializer
)
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from google.auth.exceptions import GoogleAuthError
from rest_framework import generics, status

# JWT Token Generator
def get_tokens_for_user(user):

    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token)
    }


# Job Seeker Registration
class JobSeekerRegisterView(generics.CreateAPIView):

    serializer_class = JobSeekerRegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        tokens = get_tokens_for_user(user)

        return APIResponse.success(
            message="Job Seeker registered successfully",
            data={
                "user": UserSerializer(user).data,
                "tokens": tokens
            },
            status_code=201
        )


# Employee Registration
class EmployeeRegisterView(generics.CreateAPIView):

    serializer_class = EmployeeRegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        tokens = get_tokens_for_user(user)

        return APIResponse.success(
            message='Employee registered successfully',
            data= {
                "user": UserSerializer(user).data,
                "tokens": tokens
            },
            status_code = status.HTTP_201_CREATED
        )



# Login (Job Seeker + Employee)
class LoginView(generics.GenericAPIView):

    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']

        tokens = get_tokens_for_user(user)

        return APIResponse.success(
            message="Login successful",
            data={
                "user": UserSerializer(user).data,
                "tokens": tokens
            },
            status_code=status.HTTP_200_OK
        )

class ProfileView(generics.RetrieveUpdateAPIView):

    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

    def retrieve(self, request, *args, **kwargs):

        serializer = self.get_serializer(self.get_object())

        return APIResponse.success(
            message="Profile fetched successfully",
            data=serializer.data
        )

    def update(self, request, *args, **kwargs):

        partial = kwargs.pop('partial', False)

        serializer = self.get_serializer(
            self.get_object(),
            data=request.data,
            partial=partial
        )

        if not serializer.is_valid():
            return APIResponse.error(
                message="Profile update failed",
                errors=serializer.errors
            )

        serializer.save()

        return APIResponse.success(
            message="Profile updated successfully",
            data=serializer.data
        )

# 1. Forgot Password - Send OTP
class ForgotPasswordView(generics.GenericAPIView):

    serializer_class = ForgotPasswordSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']

        user = User.objects.filter(
            email__iexact=email,
            is_active=True
        ).first()

        # Do not reveal whether an account exists
        if user:

            otp = str(secrets.randbelow(900000) + 100000)

            # Invalidate previous OTPs
            PasswordResetOTP.objects.filter(
                user=user,
                is_used=False
            ).update(is_used=True)

            # Save hashed OTP
            PasswordResetOTP.objects.create(
                user=user,
                otp_hash=make_password(otp),
                expires_at=timezone.now() + timedelta(minutes=5)
            )

            # Send OTP email
            send_mail(
                subject='JobMitra - Password Reset OTP',
                message=f"""
Hello {user.username},

Your JobMitra password reset OTP is: {otp}

This OTP will expire in 5 minutes.

If you did not request this, please ignore this email.

JobMitra Team
                """,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False
            )

        return APIResponse.success(
            message="If an account exists with this email, an OTP has been sent.",
            data=None,
            status_code=status.HTTP_200_OK
        )


# 2. Verify OTP and Reset Password
class VerifyOTPView(generics.GenericAPIView):

    serializer_class = VerifyOTPSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        otp = serializer.validated_data['otp']
        new_password = serializer.validated_data['new_password']

        user = User.objects.filter(
            email__iexact=email,
            is_active=True
        ).first()

        if not user:
            return APIResponse.error(
                message="Invalid or expired OTP.",
                status_code=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():

            otp_record = PasswordResetOTP.objects.select_for_update().filter(
                user=user,
                is_used=False
            ).order_by('-created_at').first()

            if not otp_record:
                return APIResponse.error(
                    message="Invalid or expired OTP.",
                    status_code=status.HTTP_400_BAD_REQUEST
                )

            if otp_record.expires_at < timezone.now():
                otp_record.is_used = True
                otp_record.save(update_fields=['is_used'])

                return APIResponse.error(
                    message="OTP has expired.",
                    status_code=status.HTTP_400_BAD_REQUEST
                )

            if otp_record.attempts >= 5:
                otp_record.is_used = True
                otp_record.save(update_fields=['is_used'])

                return APIResponse.error(
                    message="Maximum OTP attempts exceeded.",
                    status_code=status.HTTP_400_BAD_REQUEST
                )

            if not check_password(otp, otp_record.otp_hash):

                otp_record.attempts += 1

                if otp_record.attempts >= 5:
                    otp_record.is_used = True

                otp_record.save()

                return APIResponse.error(
                    message="Invalid or expired OTP.",
                    status_code=status.HTTP_400_BAD_REQUEST
                )

            # Update password
            user.set_password(new_password)
            user.save(update_fields=['password'])

            # Invalidate all outstanding OTPs
            PasswordResetOTP.objects.filter(
                user=user,
                is_used=False
            ).update(is_used=True)

        return APIResponse.success(
            message="Password reset successfully. Please login with your new password.",
            data=None,
            status_code=status.HTTP_200_OK
        )

class GoogleLoginView(generics.GenericAPIView):

    serializer_class = GoogleLoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        google_token = serializer.validated_data['id_token']
        user_type = serializer.validated_data.get('user_type')
        company_name = serializer.validated_data.get(
            'company_name', ''
        )
        # 1. Verify Google ID Token
        try:

            google_data = id_token.verify_oauth2_token(
                google_token,
                google_requests.Request(),
                settings.GOOGLE_CLIENT_ID
            )

        except (ValueError, GoogleAuthError):

            return APIResponse.error(
                message="Invalid Google authentication token.",
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        # 2. Get verified Google information
        google_id = google_data.get('sub')
        email = google_data.get('email', '').lower()
        email_verified = google_data.get('email_verified', False)

        if not google_id or not email or not email_verified:

            return APIResponse.error(
                message="Google account email is not verified.",
                status_code=status.HTTP_400_BAD_REQUEST
            )

        # 3. Find existing Google account
        user = User.objects.filter(
            google_id=google_id
        ).first()

        is_new_user = False

        if user:

            # Existing account: use stored role
            if not user.is_active:
                return APIResponse.error(
                    message="Your account is inactive.",
                    status_code=status.HTTP_403_FORBIDDEN
                )

        else:

            # 4. Check whether email already exists
            user = User.objects.filter(
                email__iexact=email
            ).first()

            if user:

                if not user.is_active:
                    return APIResponse.error(
                        message="Your account is inactive.",
                        status_code=status.HTTP_403_FORBIDDEN
                    )

                # Link Google only when its verified email
                # matches the existing account.
                if user.google_id and user.google_id != google_id:
                    return APIResponse.error(
                        message="This email is linked to another Google account.",
                        status_code=status.HTTP_409_CONFLICT
                    )

                if user.google_id is None:
                    user.google_id = google_id
                    user.email_verified = True
                    user.save(
                        update_fields=[
                            'google_id',
                            'email_verified'
                        ]
                    )

            else:

                # 5. New registration
                if user_type not in ['job_seeker', 'employee']:

                    return APIResponse.error(
                        message="Please select a valid account type.",
                        status_code=status.HTTP_400_BAD_REQUEST
                    )

                if user_type == 'employee' and not company_name.strip():

                    return APIResponse.error(
                        message="Company name is required for employee registration.",
                        status_code=status.HTTP_400_BAD_REQUEST
                    )

                is_new_user = True

        # 6. Create new user if required
        try:

            with transaction.atomic():

                if is_new_user:

                    user = User.objects.create_user(
                        username=f"google_{uuid.uuid4().hex}",
                        email=email,
                        password=None,
                        user_type=user_type,
                        auth_provider='google',
                        google_id=google_id,
                        email_verified=True,
                        first_name=google_data.get('given_name', ''),
                        last_name=google_data.get('family_name', '')
                    )

                    # Create employee profile
                    if user_type == 'employee':
                        Employee.objects.create(
                            user=user,
                            company_name=company_name.strip(),
                            team_size=serializer.validated_data.get('team_size'),
                            hq_city=serializer.validated_data.get('hq_city')
                        )

        except Exception:
            # Log the actual exception in production.
            raise

        # 7. Generate JWT tokens
        tokens = get_tokens_for_user(user)

        # 8. Standard response
        return APIResponse.success(
            message=(
                "Google registration successful"
                if is_new_user
                else "Google login successful"
            ),
            data={
                "user": UserSerializer(user).data,
                "tokens": tokens,
                "is_new_user": is_new_user
            },
            status_code=(
                status.HTTP_201_CREATED
                if is_new_user
                else status.HTTP_200_OK
            )
        )
