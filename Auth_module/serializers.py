from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Employee, CandidateProfile


# Common User Serializer
class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'phone',
            'profile_image',
            'user_type',
        ]


# Job Seeker Registration
class JobSeekerRegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    current_role = serializers.CharField(max_length=64)
    desired_role = serializers.CharField(max_length=64)
    current_city = serializers.CharField(max_length=64)
    preferred_city = serializers.CharField(max_length=64)

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password',
            'phone',
            'profile_image',
            'current_role',
            'desired_role',
            'current_city',
            'preferred_city',
        ]
    @transaction.atomic
    def create(self, validated_data):
        current_role = validated_data.pop('current_role')
        desired_role = validated_data.pop('desired_role')
        current_city = validated_data.pop('current_city')
        preferred_city = validated_data.pop('preferred_city')

        user = User.objects.create_user(
            username=validated_data['username'],
            first_name='',
            last_name='',
            email=validated_data['email'],
            password=validated_data['password'],
            phone=validated_data.get('phone'),
            profile_image=validated_data.get('profile_image'),
            user_type='job_seeker'
        )
        CandidateProfile.objects.create(
            user=user,
            current_role=current_role,
            desired_role=desired_role,
            current_city=current_city,
            preferred_city=preferred_city
        )
        return user


# Employee Registration
class EmployeeRegisterSerializer(serializers.Serializer):

    # User Information
    username = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )
    phone = serializers.CharField(
        max_length=10,
        required=False,
        allow_blank=True
    )
    team_size = serializers.ChoiceField(
        choices=Employee.TEAM_SIZE_CHOICES,
        required=False
    )

    hq_city = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True
    )
    # Company Information
    company_name = serializers.CharField()
    designation = serializers.CharField(
        required=False,
        allow_blank=True
    )
    company_website = serializers.URLField(
        required=False,
        allow_blank=True
    )
    company_address = serializers.CharField(
        required=False,
        allow_blank=True
    )
    company_logo = serializers.ImageField(
        required=False,
        allow_null=True
    )

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "Email already registered."
            )
        return value.lower()

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "Username already taken."
            )
        return value

    def create(self, validated_data):
        # Create User
        user = User.objects.create_user(
            username=validated_data['username'],
            first_name='',
            last_name='',
            email=validated_data['email'],
            password=validated_data['password'],
            phone=validated_data.get('phone'),
            user_type='employee'
        )

        # Create Employee Profile
        Employee.objects.create(
            user=user,
            company_name=validated_data['company_name'],
            designation=validated_data.get('designation', ''),
            company_website=validated_data.get('company_website', ''),
            company_address=validated_data.get('company_address', ''),
            team_size = validated_data.get('team_size') or None,
            hq_city = validated_data.get('hq_city', ''),
            company_logo = validated_data.get('company_logo')
        )

        return user


# Login Serializer
class LoginSerializer(serializers.Serializer):

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):

        email = attrs.get('email')
        password = attrs.get('password')

        try:
            user_obj = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                "Invalid email or password"
            )

        user = authenticate(
            username=user_obj.username,
            password=password
        )

        if not user:
            raise serializers.ValidationError(
                "Invalid email or password"
            )

        attrs['user'] = user

        return attrs


class ProfileSerializer(serializers.ModelSerializer):

    company_name = serializers.CharField(
        source='employee_profile.company_name',
        required=False
    )

    designation = serializers.CharField(
        source='employee_profile.designation',
        required=False,
        allow_blank=True
    )

    company_website = serializers.URLField(
        source='employee_profile.company_website',
        required=False,
        allow_blank=True
    )

    company_address = serializers.CharField(
        source='employee_profile.company_address',
        required=False,
        allow_blank=True
    )

    company_logo = serializers.ImageField(
        source='employee_profile.company_logo',
        required=False,
        allow_null=True
    )
    current_role = serializers.CharField(
        source='candidate_profile.current_role',
        required=False,
        allow_blank=True,
        allow_null=True
    )
    desired_role = serializers.CharField(
        source='candidate_profile.desired_role',
        required=False,
        allow_blank=True,
        allow_null=True
    )
    current_salary = serializers.IntegerField(
        source='candidate_profile.current_salary',
        required=False,
        allow_null=True
    )
    expected_salary = serializers.IntegerField(
        source='candidate_profile.expected_salary',
        required=False,
        allow_null=True
    )
    experience = serializers.DecimalField(
        source='candidate_profile.experience',
        required=False,
        allow_null=True,
        max_digits=4,
        decimal_places=1
    )
    current_city = serializers.CharField(
        source='candidate_profile.current_city',
        required=False,
        allow_blank=True,
        allow_null=True
    )
    preferred_city = serializers.CharField(
        source='candidate_profile.preferred_city',
        required=False,
        allow_blank=True,
        allow_null=True
    )
    resume = serializers.FileField(
        source='candidate_profile.resume',
        required=False,
        allow_null=True
    )

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'profile_image',
            'user_type',
            'company_name',
            'designation',
            'company_website',
            'company_address',
            'company_logo',
            'current_role',
            'desired_role',
            'current_salary',
            'expected_salary',
            'experience',
            'current_city',
            'preferred_city',
            'resume'
        ]

        read_only_fields = ['id', 'email', 'user_type']

    def to_representation(self, instance):

        data = super().to_representation(instance)

        # Remove company fields for Job Seekers
        if instance.user_type == 'job_seeker':
            for field in [
                'company_name',
                'designation',
                'company_website',
                'company_address',
                'company_logo'
            ]:
                data.pop(field, None)

        return data

    def update(self, instance, validated_data):

        employee_data = validated_data.pop(
            'employee_profile', {}
        )

        candidate_data = validated_data.pop(
            'candidate_profile', {}
        )

        # Update User
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        # Update Employee Profile
        if instance.user_type == 'employee' and employee_data:
            employee = instance.employee_profile

            for attr, value in employee_data.items():
                setattr(employee, attr, value)

            employee.save()

        # Update Candidate Profile
        elif instance.user_type == 'job_seeker' and candidate_data:
            candidate = instance.candidate_profile

            for attr, value in candidate_data.items():
                setattr(candidate, attr, value)

            candidate.save()

        return instance

class ForgotPasswordSerializer(serializers.Serializer):

    email = serializers.EmailField()


class VerifyOTPSerializer(serializers.Serializer):

    email = serializers.EmailField()

    otp = serializers.RegexField(
        regex=r'^\d{6}$',
        error_messages={
            'invalid': 'OTP must be exactly 6 digits.'
        }
    )

    new_password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )

class GoogleLoginSerializer(serializers.Serializer):

    id_token = serializers.CharField(
        required=True
    )

    user_type = serializers.ChoiceField(
        choices=[
            ('job_seeker', 'Job Seeker'),
            ('employee', 'Employee')
        ],
        required=False
    )

    company_name = serializers.CharField(
        required=False,
        allow_blank=True
    )
    team_size = serializers.ChoiceField(
        choices=Employee.TEAM_SIZE_CHOICES,
        required=False
    )

    hq_city = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True
    )
