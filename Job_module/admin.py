from django.contrib import admin
from .models import Job


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'employee',
        'job_type',
        'work_mode',
        'city',
        'status',
        'created_at'
    )

    list_filter = (
        'status',
        'job_type',
        'work_mode',
        'city'
    )

    search_fields = (
        'title',
        'description',
        'employee__company_name'
    )

    readonly_fields = (
        'id',
        'created_at',
        'updated_at',
        'published_at'
    )