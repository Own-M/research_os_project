from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from .models import (
    Submission, ReviewFeedback, StudentProfile, AuditLog, Stage,
    SubmissionStatus, ReviewVerdict
)
from .serializers import SubmissionSerializer, ReviewFeedbackSerializer

# ==========================================
# 1. SERIALIZERS (Data Validators)
# ==========================================

class SubmissionSerializer(viewsets.serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ['id', 'student', 'stage', 'file_url', 'version', 'status', 'submitted_at']
        read_only_fields = ['student', 'version', 'status', 'submitted_at']

class ReviewFeedbackSerializer(viewsets.serializers.ModelSerializer):
    class Meta:
        model = ReviewFeedback
        fields = ['submission', 'rubric_scores', 'inline_comments', 'verdict']

# ==========================================
# 2. VIEWS & STATE MACHINE LOGIC
# ==========================================

class SubmissionViewSet(viewsets.ModelViewSet):
    """API for Students to upload and track submissions."""
    serializer_class = SubmissionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Student can only see their own submissions
        return Submission.objects.filter(student__user=self.request.user)

    @transaction.atomic
    def perform_create(self, serializer):
        student_profile = self.request.user.student_profile
        current_stage = Stage.objects.get(order_sequence=student_profile.current_stage)

        # Logic: Find if there's a previous rejected version to increment version number
        last_submission = Submission.objects.filter(student=student_profile, stage=current_stage).order_by('-version').first()
        new_version = (last_submission.version + 1) if last_submission else 1

        submission = serializer.save(
            student=student_profile,
            stage=current_stage,
            version=new_version,
            status=SubmissionStatus.SUBMITTED # Locks the file automatically
        )

        # Create Audit Log (Immutable History)
        AuditLog.objects.create(
            user=self.request.user,
            action=f"SUBMISSION_UPLOADED_V{new_version}",
            entity_type="Submission",
            entity_id=submission.id,
            ip_address=self.request.META.get('REMOTE_ADDR')
        )


class ReviewViewSet(viewsets.ModelViewSet):
    """API for Supervisors to evaluate and control the Workflow Gates."""
    serializer_class = ReviewFeedbackSerializer
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        submission = serializer.validated_data['submission']
        verdict = serializer.validated_data['verdict']

        # Security: Only assigned supervisor can review
        if submission.student.cluster.lead_supervisor != request.user:
            return Response({"error": "You are not assigned to this cluster."}, status=status.HTTP_403_FORBIDDEN)

        # 1. Save the Feedback
        feedback = serializer.save(reviewer=request.user)

        # 2. THE GATED WORKFLOW ENGINE LOGIC
        student_profile = submission.student

        if verdict == ReviewVerdict.APPROVED:
            # Unlock Next Stage
            submission.status = SubmissionStatus.APPROVED
            submission.save()

            student_profile.current_stage += 1 # Bumps the student to the next workflow stage
            student_profile.save()

            log_action = f"STAGE_{submission.stage.order_sequence}_APPROVED_AND_UNLOCKED_NEXT"

        elif verdict == ReviewVerdict.NEEDS_WORK:
            # Push back for Revision
            submission.status = SubmissionStatus.REVISION_REQ
            submission.save()
            log_action = f"REVISION_REQUESTED_FOR_STAGE_{submission.stage.order_sequence}"

        else: # REJECTED
            submission.status = SubmissionStatus.DRAFT
            submission.save()
            log_action = f"SUBMISSION_REJECTED"

        # 3. Create Audit Log for the Supervisor's action
        AuditLog.objects.create(
            user=request.user,
            action=log_action,
            entity_type="ReviewFeedback",
            entity_id=feedback.id,
            ip_address=request.META.get('REMOTE_ADDR')
        )

        # Note: Here we would trigger Celery Tasks for email notifications
        # e.g., send_status_email.delay(student_profile.user.email, verdict)

        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)