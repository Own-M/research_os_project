from django.contrib import admin
from .models import ApplicationStatus, EnrollmentStatus, Cohort, Cluster, FellowshipApplication, StudentProfile

@admin.register(Cohort)
class CohortAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'start_date', 'capacity', 'is_active')
    list_filter = ('status', 'is_active')
    search_fields = ('title',)

@admin.register(Cluster)
class ClusterAdmin(admin.ModelAdmin):
    list_display = ('name', 'cohort', 'lead_supervisor', 'theme')
    list_filter = ('cohort',)
    search_fields = ('name', 'theme')

@admin.register(FellowshipApplication)
class FellowshipApplicationAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'university', 'research_theme', 'status', 'overall_merit_score')
    list_filter = ('status', 'research_theme', 'degree_level')
    search_fields = ('full_name', 'email', 'university', 'proposed_question')
    readonly_fields = ('uuid', 'applied_at')

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    # 'cohort' er bodole 'cluster__cohort' use kora hoyeche filter-e
    list_display = ('user', 'get_cohort', 'cluster', 'current_stage', 'enrollment_status')
    list_filter = ('enrollment_status', 'cluster__cohort', 'current_stage')
    search_fields = ('user__username', 'user__first_name', 'user__last_name')

    def get_cohort(self, obj):
        return obj.cohort
    get_cohort.short_description = 'Cohort'