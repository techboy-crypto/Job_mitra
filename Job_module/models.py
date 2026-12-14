
import uuid

from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings


class Job(models.Model):

    # Job Types
    JOB_TYPE_CHOICES = (
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('freelance', 'Freelance'),
    )

    # Work Modes
    WORK_MODE_CHOICES = (
        ('onsite', 'On-site'),
        ('remote', 'Remote'),
        ('hybrid', 'Hybrid'),
    )

    # Job Status
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('closed', 'Closed'),
    )

    # Primary Key
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    # Employer who posted the job
    employee = models.ForeignKey(
        'Auth_module.Employee',
        on_delete=models.CASCADE,
        related_name='jobs'
    )

    # Basic Job Information
    title = models.CharField(
        max_length=255
    )

    description = models.TextField()
    responsibilities = models.TextField(blank=True)
    requirements = models.TextField(blank=True)
    job_type = models.CharField(max_length=20,choices=JOB_TYPE_CHOICES)
    work_mode = models.CharField(max_length=20,choices=WORK_MODE_CHOICES)

    experience_min = models.PositiveSmallIntegerField(
        default=0
    )

    experience_max = models.PositiveSmallIntegerField(
        default=0
    )

    # Salary Details
    salary_min = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    salary_max = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    salary_currency = models.CharField(
        max_length=3,
        default='INR'
    )

    is_salary_disclosed = models.BooleanField(
        default=True
    )

    # Job Location
    country = models.CharField(
        max_length=100,
        default='India'
    )

    state = models.CharField(
        max_length=100,
        blank=True
    )

    city = models.CharField(
        max_length=100
    )

    # Required Skills
    skills = models.JSONField(
        default=list,
        blank=True
    )

    # Number of Vacancies
    vacancies = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    # Application Deadline
    application_deadline = models.DateField(
        null=True,
        blank=True
    )

    # Job Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        db_index=True
    )

    # Featured Job
    is_featured = models.BooleanField(
        default=False
    )

    # Timestamps
    published_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']

        indexes = [
            models.Index(
                fields=['city', 'status'],
                name='job_city_status_idx'
            ),
            models.Index(
                fields=['job_type', 'work_mode'],
                name='job_type_mode_idx'
            ),
        ]

    def __str__(self):
        return self.title

class SavedJob(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='saved_jobs'
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='saved_by'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['candidate', 'job'],
                name='unique_saved_job_per_candidate'
            )
        ]

    def __str__(self):
        return f"{self.candidate.email} saved {self.job.title}"


class JobApplication(models.Model):
    STATUS_CHOICES = (
        ('applied', 'Applied'),
        ('under_review', 'Under Review'),
        ('shortlisted', 'Shortlisted'),
        ('interview', 'Interview Scheduled'),
        ('offer_received', 'Offer Received'),
        ('rejected', 'Rejected'),
        ('hired', 'Hired'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applications'
    )
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='job_applications'
    )
    status = models.CharField(
        max_length=24,
        choices=STATUS_CHOICES,
        default='applied',
        db_index=True
    )
    resume_title = models.CharField(max_length=255, blank=True)
    cover_note = models.TextField(blank=True)
    stage_note = models.CharField(max_length=255, blank=True)
    applied_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-applied_at']
        constraints = [
            models.UniqueConstraint(
                fields=['job', 'candidate'],
                name='unique_application_per_job_candidate'
            )
        ]

    def __str__(self):
        return f"{self.candidate.email} -> {self.job.title} ({self.status})"


class InterviewSchedule(models.Model):
    MODE_CHOICES = (
        ('google_meet', 'Video Call (Google Meet)'),
        ('zoom', 'Video Call (Zoom)'),
        ('onsite', 'On-site Office'),
        ('phone', 'Phone Screen'),
    )

    STATUS_CHOICES = (
        ('upcoming', 'Upcoming'),
        ('pending_confirmation', 'Pending Confirmation'),
        ('completed', 'Completed'),
        ('reschedule_requested', 'Reschedule Requested'),
        ('cancelled', 'Cancelled'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(
        JobApplication,
        on_delete=models.CASCADE,
        related_name='interviews'
    )
    round_name = models.CharField(max_length=128)
    scheduled_date = models.DateField()
    scheduled_time = models.CharField(max_length=50)
    mode = models.CharField(max_length=24, choices=MODE_CHOICES, default='google_meet')
    interviewer_name = models.CharField(max_length=128, blank=True)
    meeting_link_or_address = models.CharField(max_length=255, blank=True)
    prep_notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=24,
        choices=STATUS_CHOICES,
        default='upcoming',
        db_index=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['scheduled_date', 'created_at']

    def __str__(self):
        return f"{self.application.candidate.email} - {self.round_name}"