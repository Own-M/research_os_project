from django.db import models
from django.utils import timezone
from django.conf import settings
import uuid

class ApplicationStatus(models.TextChoices):
    APPLIED = 'APPLIED', 'Applied'
    SHORTLISTED = 'SHORTLISTED', 'Shortlisted'
    INTERVIEWED = 'INTERVIEWED', 'Interviewed'
    OFFER_SENT = 'OFFER_SENT', 'Offer Sent'
    ENROLLED = 'ENROLLED', 'Enrolled'
    REJECTED = 'REJECTED', 'Rejected'

class EnrollmentStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    ENROLLED = 'ENROLLED', 'Active Scholar'
    GRADUATED = 'GRADUATED', 'Graduated'
    SUSPENDED = 'SUSPENDED', 'Suspended'

class CohortStatus(models.TextChoices):
    PLANNING = 'PLANNING', 'Planning'
    ACTIVE = 'ACTIVE', 'Active'
    COMPLETED = 'COMPLETED', 'Completed'

class Cohort(models.Model):
    """
    Cohort represents a specific batch of the fellowship.
    Modified to match admin list_display expectations.
    """
    title = models.CharField(max_length=100) # Changed from 'name' to 'title'
    start_date = models.DateField()
    end_date = models.DateField()
    capacity = models.PositiveIntegerField(default=100) # Added 'capacity'
    status = models.CharField(
        max_length=20, 
        choices=CohortStatus.choices, 
        default=CohortStatus.PLANNING
    ) # Added 'status'
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class Cluster(models.Model):
    """
    Cluster represents a small research group within a cohort.
    Typically 10 students + 1 Lead Supervisor.
    """
    name = models.CharField(max_length=100)
    cohort = models.ForeignKey(Cohort, on_delete=models.CASCADE, related_name='clusters')
    theme = models.CharField(max_length=255, blank=True, null=True) # Added 'theme'
    lead_supervisor = models.ForeignKey(
        settings.AUTH_USER_MODEL, # Changed to AUTH_USER_MODEL
        on_delete=models.SET_NULL, 
        null=True, 
        limit_choices_to={'is_staff': True}
    )

    def __str__(self):
        return f"{self.name} ({self.cohort.title})"

class FellowshipApplication(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    full_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    university = models.CharField(max_length=255)
    degree_level = models.CharField(max_length=100)
    field_of_study = models.CharField(max_length=255)
    cgpa = models.CharField(max_length=10, blank=True, null=True)
    has_research_experience = models.BooleanField(default=False)
    writing_sample_text = models.TextField()
    research_theme = models.CharField(max_length=255)
    proposed_question = models.TextField()
    weekly_commitment_hours = models.IntegerField()
    overall_merit_score = models.FloatField(default=0.0)
    status = models.CharField(max_length=20, choices=ApplicationStatus.choices, default=ApplicationStatus.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)
    interview_time = models.DateTimeField(null=True, blank=True)
    payment_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.full_name} - {self.status}"

class StudentProfile(models.Model):
    """
    StudentProfile links a User to their Fellowship details and progress.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, # Changed to AUTH_USER_MODEL
        on_delete=models.CASCADE, 
        related_name='student_profile'
    )
    application = models.OneToOneField(FellowshipApplication, on_delete=models.SET_NULL, null=True, blank=True)
    cluster = models.ForeignKey(Cluster, on_delete=models.SET_NULL, null=True, blank=True, related_name='students')
    current_stage = models.IntegerField(default=0) # Phase tracking
    enrollment_status = models.CharField(
        max_length=20, 
        choices=EnrollmentStatus.choices, 
        default=EnrollmentStatus.PENDING
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    @property
    def cohort(self):
        """Allows access to cohort through the cluster."""
        if self.cluster:
            return self.cluster.cohort
        return None

    def __str__(self):
        return f"Scholar: {self.user.get_full_name()} (Stage {self.current_stage})"