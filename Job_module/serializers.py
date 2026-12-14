
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import serializers
from .models import InterviewSchedule, Job, JobApplication, SavedJob


# Common validation
class JobValidationMixin:

    def validate(self, attrs):

        # Salary validation
        salary_min = attrs.get(
            'salary_min',
            getattr(self.instance, 'salary_min', None)
        )

        salary_max = attrs.get(
            'salary_max',
            getattr(self.instance, 'salary_max', None)
        )

        if (
            salary_min is not None
            and salary_max is not None
            and salary_min > salary_max
        ):
            raise serializers.ValidationError({
                'salary_max': 'Maximum salary must be greater than or equal to minimum salary.'
            })

        # Experience validation
        experience_min = attrs.get(
            'experience_min',
            getattr(self.instance, 'experience_min', 0)
        )

        experience_max = attrs.get(
            'experience_max',
            getattr(self.instance, 'experience_max', 0)
        )

        if experience_min > experience_max:
            raise serializers.ValidationError({
                'experience_max': 'Maximum experience must be greater than or equal to minimum experience.'
            })

        # Application deadline validation
        deadline = attrs.get(
            'application_deadline',
            getattr(self.instance, 'application_deadline', None)
        )

        if deadline and deadline < timezone.localdate():
            raise serializers.ValidationError({
                'application_deadline': 'Application deadline cannot be in the past.'
            })

        return attrs


# 1. Create Job Serializer
class JobCreateSerializer(
    JobValidationMixin,
    serializers.ModelSerializer
):

    skills = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False,
        allow_empty=True
    )

    class Meta:
        model = Job

        fields = [
            'id',
            'title',
            'description',
            'responsibilities',
            'requirements',
            'job_type',
            'work_mode',
            'experience_min',
            'experience_max',
            'salary_min',
            'salary_max',
            'salary_currency',
            'is_salary_disclosed',
            'country',
            'state',
            'city',
            'skills',
            'vacancies',
            'application_deadline',
        ]

        read_only_fields = ['id']


# 2. Update Job Serializer
class JobUpdateSerializer(
    JobValidationMixin,
    serializers.ModelSerializer
):

    skills = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False,
        allow_empty=True
    )

    class Meta:
        model = Job

        fields = [
            'id',
            'title',
            'description',
            'responsibilities',
            'requirements',
            'job_type',
            'work_mode',
            'experience_min',
            'experience_max',
            'salary_min',
            'salary_max',
            'salary_currency',
            'is_salary_disclosed',
            'country',
            'state',
            'city',
            'skills',
            'vacancies',
            'application_deadline',
            'status',
        ]

        read_only_fields = ['id']


# 3. Job List Serializer
class JobListSerializer(serializers.ModelSerializer):

    company_name = serializers.CharField(
        source='employee.company_name',
        read_only=True
    )

    company_logo = serializers.ImageField(
        source='employee.company_logo',
        read_only=True
    )

    hq_city = serializers.CharField(
        source='employee.hq_city',
        read_only=True
    )

    team_size = serializers.CharField(
        source='employee.team_size',
        read_only=True
    )

    class Meta:
        model = Job

        fields = [
            'id',
            'title',
            'description',
            'job_type',
            'work_mode',
            'experience_min',
            'experience_max',
            'salary_min',
            'salary_max',
            'salary_currency',
            'is_salary_disclosed',
            'country',
            'state',
            'city',
            'skills',
            'vacancies',
            'application_deadline',
            'status',
            'is_featured',
            'created_at',

            # Company Information
            'company_name',
            'company_logo',
            'hq_city',
            'team_size',
        ]

        read_only_fields = fields

class DashboardJobSummarySerializer(serializers.ModelSerializer):
    applicants_count = serializers.IntegerField(read_only=True, default=0)
    shortlisted_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Job
        fields = [
            'id',
            'title',
            'job_type',
            'work_mode',
            'city',
            'state',
            'salary_min',
            'salary_max',
            'salary_currency',
            'status',
            'is_featured',
            'applicants_count',
            'shortlisted_count',
            'created_at',
        ]


class CandidateApplicationSummarySerializer(serializers.ModelSerializer):
    job_id = serializers.UUIDField(source='job.id', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)
    company_name = serializers.CharField(source='job.employee.company_name', read_only=True)
    city = serializers.CharField(source='job.city', read_only=True)
    work_mode = serializers.CharField(source='job.get_work_mode_display', read_only=True)
    job_type = serializers.CharField(source='job.get_job_type_display', read_only=True)
    salary_min = serializers.DecimalField(
        source='job.salary_min', max_digits=12, decimal_places=2, read_only=True
    )
    salary_max = serializers.DecimalField(
        source='job.salary_max', max_digits=12, decimal_places=2, read_only=True
    )
    status_label = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = JobApplication
        fields = [
            'id',
            'job_id',
            'job_title',
            'company_name',
            'city',
            'work_mode',
            'job_type',
            'salary_min',
            'salary_max',
            'status',
            'status_label',
            'stage_note',
            'resume_title',
            'applied_at',
        ]


class EmployerApplicantSummarySerializer(serializers.ModelSerializer):
    candidate_id = serializers.UUIDField(source='candidate.id', read_only=True)
    candidate_username = serializers.CharField(source='candidate.username', read_only=True)
    candidate_email = serializers.EmailField(source='candidate.email', read_only=True)
    current_role = serializers.SerializerMethodField()
    current_city = serializers.SerializerMethodField()
    experience = serializers.SerializerMethodField()
    expected_salary = serializers.SerializerMethodField()
    job_id = serializers.UUIDField(source='job.id', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = JobApplication
        fields = [
            'id',
            'candidate_id',
            'candidate_username',
            'candidate_email',
            'current_role',
            'current_city',
            'experience',
            'expected_salary',
            'job_id',
            'job_title',
            'status',
            'status_label',
            'resume_title',
            'applied_at',
        ]

    def get_current_role(self, obj):
        profile = getattr(obj.candidate, 'candidate_profile', None)
        return profile.current_role if profile else None

    def get_current_city(self, obj):
        profile = getattr(obj.candidate, 'candidate_profile', None)
        return profile.current_city if profile else None

    def get_experience(self, obj):
        profile = getattr(obj.candidate, 'candidate_profile', None)
        return profile.experience if profile else None

    def get_expected_salary(self, obj):
        profile = getattr(obj.candidate, 'candidate_profile', None)
        return profile.expected_salary if profile else None


class DashboardInterviewSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source='application.job.title', read_only=True)
    company_name = serializers.CharField(
        source='application.job.employee.company_name', read_only=True
    )
    candidate_username = serializers.CharField(
        source='application.candidate.username', read_only=True
    )
    mode_label = serializers.CharField(source='get_mode_display', read_only=True)
    status_label = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = InterviewSchedule
        fields = [
            'id',
            'application_id',
            'job_title',
            'company_name',
            'candidate_username',
            'round_name',
            'scheduled_date',
            'scheduled_time',
            'mode',
            'mode_label',
            'interviewer_name',
            'meeting_link_or_address',
            'prep_notes',
            'status',
            'status_label',
        ]


class CandidateDashboardSerializer(serializers.Serializer):
    """
    Serializes the signed-in Job Seeker's dashboard summary, stats,
    applications, interviews, and recommended published jobs.
    """

    profile = serializers.DictField(read_only=True)
    stats = serializers.DictField(read_only=True)
    recent_applications = CandidateApplicationSummarySerializer(
        many=True, read_only=True
    )
    upcoming_interviews = DashboardInterviewSerializer(
        many=True, read_only=True
    )
    recommended_jobs = JobListSerializer(many=True, read_only=True)

    def to_representation(self, user):
        profile = getattr(user, 'candidate_profile', None)

        completion_checks = [
            bool(user.username),
            bool(user.email),
            bool(user.phone),
            bool(user.profile_image),
            bool(profile and profile.current_role),
            bool(profile and profile.desired_role),
            bool(profile and profile.current_city),
            bool(profile and profile.preferred_city),
            bool(profile and profile.experience is not None),
            bool(profile and profile.expected_salary is not None),
            bool(profile and profile.resume),
        ]
        profile_completion = round(
            (sum(completion_checks) / len(completion_checks)) * 100
        )

        applications_qs = (
            JobApplication.objects.filter(candidate=user)
            .select_related('job', 'job__employee')
            .order_by('-applied_at')
        )
        saved_jobs_count = SavedJob.objects.filter(candidate=user).count()
        interviews_qs = (
            InterviewSchedule.objects.filter(
                application__candidate=user,
                status__in=['upcoming', 'pending_confirmation']
            )
            .select_related('application__job', 'application__job__employee')
            .order_by('scheduled_date')
        )

        published_jobs = Job.objects.filter(status='published').select_related(
            'employee'
        )
        if profile and (profile.preferred_city or profile.desired_role):
            recommended_qs = published_jobs.filter(
                Q(city__icontains=profile.preferred_city or '')
                | Q(title__icontains=profile.desired_role or '')
            ).distinct()[:4]
            if not recommended_qs:
                recommended_qs = published_jobs[:4]
        else:
            recommended_qs = published_jobs[:4]

        return {
            "profile": {
                "id": str(user.id),
                "username": user.username,
                "email": user.email,
                "phone": user.phone,
                "current_role": profile.current_role if profile else None,
                "desired_role": profile.desired_role if profile else None,
                "current_city": profile.current_city if profile else None,
                "preferred_city": profile.preferred_city if profile else None,
                "has_resume": bool(profile and profile.resume),
                "profile_completion": profile_completion,
            },
            "stats": {
                "applied_count": applications_qs.count(),
                "saved_count": saved_jobs_count,
                "upcoming_interviews_count": interviews_qs.count(),
            },
            "recent_applications": CandidateApplicationSummarySerializer(
                applications_qs[:5], many=True, context=self.context
            ).data,
            "upcoming_interviews": DashboardInterviewSerializer(
                interviews_qs[:5], many=True, context=self.context
            ).data,
            "recommended_jobs": JobListSerializer(
                recommended_qs, many=True, context=self.context
            ).data,
        }


class EmployerDashboardSerializer(serializers.Serializer):
    """
    Serializes the signed-in Employee / Employer dashboard summary, stats,
    recent requisitions, applicants, and scheduled interviews.
    """

    company = serializers.DictField(read_only=True)
    stats = serializers.DictField(read_only=True)
    recent_jobs = DashboardJobSummarySerializer(many=True, read_only=True)
    recent_applicants = EmployerApplicantSummarySerializer(
        many=True, read_only=True
    )
    upcoming_interviews = DashboardInterviewSerializer(
        many=True, read_only=True
    )

    def to_representation(self, employee):
        user = employee.user

        jobs_qs = (
            Job.objects.filter(employee=employee)
            .annotate(
                applicants_count=Count('applications', distinct=True),
                shortlisted_count=Count(
                    'applications',
                    filter=Q(
                        applications__status__in=[
                            'shortlisted',
                            'interview',
                            'hired',
                        ]
                    ),
                    distinct=True,
                ),
            )
            .order_by('-created_at')
        )

        applicants_qs = (
            JobApplication.objects.filter(job__employee=employee)
            .select_related('job', 'candidate', 'candidate__candidate_profile')
            .order_by('-applied_at')
        )

        interviews_qs = (
            InterviewSchedule.objects.filter(application__job__employee=employee)
            .select_related(
                'application',
                'application__job',
                'application__candidate',
            )
            .order_by('scheduled_date')
        )

        return {
            "company": {
                "id": str(employee.id),
                "company_name": employee.company_name,
                "designation": employee.designation,
                "hq_city": employee.hq_city,
                "team_size": employee.team_size,
                "is_verified": employee.is_verified,
                "email": user.email,
            },
            "stats": {
                "open_jobs": jobs_qs.filter(status='published').count(),
                "draft_jobs": jobs_qs.filter(status='draft').count(),
                "total_applicants": applicants_qs.count(),
                "shortlisted_count": applicants_qs.filter(
                    status__in=['shortlisted', 'interview', 'hired']
                ).count(),
                "interviews_scheduled": interviews_qs.filter(
                    status__in=['upcoming', 'pending_confirmation']
                ).count(),
            },
            "recent_jobs": DashboardJobSummarySerializer(
                jobs_qs[:5], many=True, context=self.context
            ).data,
            "recent_applicants": EmployerApplicantSummarySerializer(
                applicants_qs[:5], many=True, context=self.context
            ).data,
            "upcoming_interviews": DashboardInterviewSerializer(
                interviews_qs[:5], many=True, context=self.context
            ).data,
        }