import uuid
from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractUser


# Main User Model
class User(AbstractUser):
    USER_TYPE = (
        ('job_seeker', 'Job Seeker'),
        ('employee', 'Employee'),
    )
    AUTH_PROVIDER = (
        ('email', 'Email'),
        ('google', 'Google'),
    )
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    first_name = models.CharField(max_length=128,blank=True,null=True)
    last_name = models.CharField(max_length=128,blank=True,null=True)
    email = models.EmailField(unique=True)
    user_type = models.CharField(max_length=32,choices=USER_TYPE,default='job_seeker')
    phone = models.CharField(max_length=10,blank=True,null=True)
    profile_image = models.ImageField(upload_to='profile_images/',blank=True,null=True)
    auth_provider = models.CharField(max_length=16,choices=AUTH_PROVIDER,default='email')
    google_id = models.CharField(max_length=255,unique=True,null=True,blank=True)
    email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.email


# Employee / Recruiter Profile
class Employee(models.Model):
    TEAM_SIZE_CHOICES = (
        ('1-10', '1-10 employees'),
        ('11-50', '11-50 employees'),
        ('51-200', '51-200 employees'),
        ('201-500', '201-500 employees'),
        ('501-1000', '501-1000 employees'),
        ('1000+', '1000+ employees'),
    )
    # UUID Primary Key
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='employee_profile')
    company_name = models.CharField(max_length=255)
    designation = models.CharField(max_length=128,blank=True)
    company_website = models.URLField(blank=True,null=True)
    company_address = models.TextField(blank=True,null=True)
    team_size = models.CharField(max_length=32,choices=TEAM_SIZE_CHOICES,blank=True,null=True)
    hq_city = models.CharField(max_length=64,blank=True,null=True)
    company_logo = models.ImageField(upload_to='company_logos/',blank=True,null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.company_name

class PasswordResetOTP(models.Model):
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name='password_reset_otps')
    otp_hash = models.CharField(max_length=128)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Password OTP - {self.user.email}"

class CandidateProfile(models.Model):
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="candidate_profile")
    current_role = models.CharField(max_length=128, blank=True, null=True)
    desired_role = models.CharField(max_length=128, blank=True, null=True)
    current_salary = models.PositiveIntegerField(max_length=128, blank=True, null=True)
    expected_salary = models.PositiveIntegerField(max_length=128, blank=True, null=True)
    experience = models.DecimalField(max_digits=4, decimal_places=1, blank=True, null=True)
    current_city = models.CharField(max_length=128, blank=True, null=True)
    preferred_city = models.CharField(max_length=128, blank=True, null=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} - {self.desired_role}"
