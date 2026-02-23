from django.db import models
from django.utils.translation import gettext_lazy as _
from academics.models import StudentProfile
from users.models import User

# ==========================================
# 1. CORE WORKFLOW MODELS
# ==========================================

class Stage(models.Model):
    name = models.CharField(max_length=100)
    order_sequence = models.IntegerField(unique=True)
    is_gated = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.order_sequence}. {self.name}"

class SubmissionStatus(models.TextChoices):
    DRAFT = 'DRAFT', _('Draft')
    SUBMITTED = 'SUBMITTED', _('Submitted')
    UNDER_REVIEW = 'UNDER_REVIEW', _('Under Review')
    REVISION_REQ = 'REVISION_REQ', _('Revision Requested')
    APPROVED = 'APPROVED', _('Approved')

class Submission(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='submissions')
    stage = models.ForeignKey(Stage, on_delete=models.CASCADE)
    file_url = models.URLField(help_text="AWS S3 Artifact Link")
    version = models.IntegerField(default=1)
    status = models.CharField(max_length=20, choices=SubmissionStatus.choices, default=SubmissionStatus.DRAFT)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.stage.name} v{self.version}"

class ReviewVerdict(models.TextChoices):
    APPROVED = 'APPROVED', _('Approved')
    NEEDS_WORK = 'NEEDS_WORK', _('Needs Revision')
    REJECTED = 'REJECTED', _('Rejected')

class ReviewFeedback(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name='feedbacks')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE)
    rubric_scores = models.JSONField(default=dict) 
    inline_comments = models.TextField()
    verdict = models.CharField(max_length=20, choices=ReviewVerdict.choices)
    reviewed_at = models.DateTimeField(auto_now_add=True)

# ==========================================
# 2. LMS & PROGRESSION MODELS (Fixed ImportError)
# ==========================================

class Module(models.Model):
    """Stage 1 লার্নিং মডিউল"""
    stage = models.ForeignKey(Stage, on_delete=models.CASCADE, related_name='workflow_modules')
    title = models.CharField(max_length=255)
    video_url = models.URLField(default="https://youtube.com", help_text="Video Link")
    content_text = models.TextField(blank=True)
    order = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.order}. {self.title}"

class QuizQuestion(models.Model):
    # related_name='questions' দেওয়া হয়েছে যাতে মডিউল থেকে questions.all দিয়ে এক্সেস করা যায়
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_answer = models.CharField(max_length=1, choices=[('A','A'), ('B','B'), ('C','C'), ('D','D')])

    def __str__(self):
        return self.question_text

class QuizAttempt(models.Model):
    """স্টুডেন্টের কুইজ রেজাল্ট"""
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    score = models.IntegerField()
    passed = models.BooleanField(default=False)
    attempted_at = models.DateTimeField(auto_now_add=True)