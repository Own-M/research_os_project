from django.contrib import admin
from .models import Stage, Submission, ReviewFeedback, Module, QuizQuestion, QuizAttempt

# ==========================================
# 1. CORE WORKFLOW REGISTRATION
# ==========================================

@admin.register(Stage)
class StageAdmin(admin.ModelAdmin):
    """গবেষণার ধাপসমূহ সেটআপ করার জন্য"""
    list_display = ('order_sequence', 'name', 'is_gated')
    ordering = ('order_sequence',)

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    """শিক্ষার্থীদের সাবমিশন ম্যানেজ করার জন্য"""
    list_display = ('student', 'stage', 'version', 'status', 'submitted_at')
    list_filter = ('status', 'stage')
    search_fields = ('student__user__username', 'student__user__email')
    readonly_fields = ('submitted_at',)

@admin.register(ReviewFeedback)
class ReviewFeedbackAdmin(admin.ModelAdmin):
    """সুপারভাইজার ফিডব্যাক ট্র্যাকিং"""
    list_display = ('submission', 'reviewer', 'verdict', 'reviewed_at')
    list_filter = ('verdict',)

# ==========================================
# 2. LMS & ASSESSMENT REGISTRATION (Fixed Model Name)
# ==========================================

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    """লার্নিং মডিউল ম্যানেজমেন্ট"""
    list_display = ('title', 'stage', 'order')
    list_filter = ('stage',)
    ordering = ('order',)

@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    """মডিউল ভিত্তিক কুইজ প্রশ্ন (নাম সংশোধন করা হয়েছে)"""
    list_display = ('question_text', 'module', 'correct_answer')
    list_filter = ('module',)

@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    """শিক্ষার্থীদের কুইজ রেজাল্ট ট্র্যাকিং"""
    list_display = ('student', 'score', 'passed', 'attempted_at')
    list_filter = ('passed',)
    readonly_fields = ('attempted_at',)