from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from django.db import transaction, models
from django.utils import timezone
from django.core.files.storage import default_storage
from datetime import timedelta

# Papers app থেকে মডেল ইম্পোর্ট করা হয়েছে AI Library-র জন্য
from papers.models import ResearchPaper 

# প্রয়োজনীয় মডেলসমূহ
from .models import (
    Submission, Stage, Module, QuizQuestion, QuizAttempt, 
    SubmissionStatus, ReviewFeedback, ReviewVerdict
)
from academics.models import StudentProfile, EnrollmentStatus
from core.models import ComplianceAgreement, Payment, PaymentStatus
from users.models import AuditLog, UserRole

# ব্যাকগ্রাউন্ড টাস্ক এবং এনালিটিক্স ইঞ্জিন
from .tasks import (
    notify_supervisor_new_submission, 
    notify_student_verdict,
    notify_supervisor_of_progression
)
from .analytics import get_system_stats

# ==========================================
# ১. ডিরেক্টর / অ্যাডমিন ড্যাশবোর্ড
# ==========================================
@login_required
def admin_dashboard(request):
    """Director Console: Intelligence Reporting & At-Risk Analytics."""
    if not request.user.is_superuser and request.user.role != UserRole.ADMIN:
        return redirect('workflow:student_dashboard')
    
    stats = get_system_stats()
    seven_days_ago = timezone.now() - timedelta(days=7)
    at_risk_students = StudentProfile.objects.filter(
        enrollment_status=EnrollmentStatus.ENROLLED
    ).exclude(submissions__submitted_at__gte=seven_days_ago).distinct()
    
    stats['at_risk_count'] = at_risk_students.count()
    audit_logs = AuditLog.objects.all().order_by('-timestamp')[:15]
    return render(request, 'admin_dashboard.html', {'stats': stats, 'audit_logs': audit_logs})

# ==========================================
# ২. স্টুডেন্ট কনসোল, সার্টিফিকেট ও রিপোর্ট কার্ড
# ==========================================
@login_required
def student_dashboard(request):
    """Student Workspace with Graduation, Financial Gating & AI Library Integration."""
    user = request.user
    
    # Role-based Redirection
    if user.role == UserRole.LEAD_SUPERVISOR: 
        return redirect('workflow:supervisor_dashboard')
    if user.role in [UserRole.METHOD_SPECIALIST, UserRole.WRITING_ADVISOR]: 
        return redirect('workflow:specialist_dashboard')
    if user.is_superuser: 
        return redirect('workflow:admin_dashboard')

    student = getattr(user, 'student_profile', None)
    if not student: 
        return HttpResponse("Profile Not Found", status=404)

    # স্টেজ ০ গেটিং: এথিক্স এগ্রিমেন্ট বাধ্যতামূলক
    if student.current_stage == 0: 
        return render(request, 'onboarding/ethics_agreement.html')

    # গ্রাজুয়েশন চেক (Graduation Check)
    total_stages = Stage.objects.count()
    is_graduated = student.current_stage > total_stages

    # ফিন্যান্সিয়াল গেট (Financial Gate)
    payment_required = False
    if student.current_stage >= 3 and not is_graduated:
        payment = Payment.objects.filter(student=student, status=PaymentStatus.PAID).exists()
        if not payment: 
            payment_required = True

    # স্টেজ এবং ফিডব্যাক ডাটা লোড করা
    current_stage_obj = Stage.objects.filter(order_sequence=student.current_stage).first()
    all_stages = Stage.objects.all().order_by('order_sequence')
    latest_feedback = ReviewFeedback.objects.filter(submission__student=student).order_by('-reviewed_at').first()

    # NEW: AI Research Library Integration (শেষ ৫টি আপলোড করা পেপার)
    ai_papers = ResearchPaper.objects.all().order_by('-uploaded_at')[:5]

    context = {
        'student': student,
        'current_stage': current_stage_obj,
        'all_stages': all_stages,
        'latest_feedback': latest_feedback,
        'payment_required': payment_required,
        'is_graduated': is_graduated,
        'ai_papers': ai_papers, # এই ডাটাটি টেমপ্লেটে পাঠানো হলো
    }
    return render(request, 'student_dashboard.html', context)

@login_required
def student_report_card(request):
    """একাডেমিক পারফরম্যান্স সামারি।"""
    student = request.user.student_profile
    performance = Submission.objects.filter(student=student, status=SubmissionStatus.APPROVED).order_by('stage__order_sequence')
    return render(request, 'workflow/student_report_card.html', {'student': student, 'performance': performance})

@login_required
def htmx_artifact_history(request):
    """সব সাবমিশনের ভার্সন হিস্ট্রি।"""
    student = request.user.student_profile
    history = Submission.objects.filter(student=student).order_by('-submitted_at')
    return render(request, 'workflow/partials/artifact_history.html', {'history': history})

@login_required
def download_certificate(request):
    """গ্রাজুয়েটেড স্টুডেন্টদের জন্য অটোমেটেড সার্টিফিকেট জেনারেশন।"""
    student = request.user.student_profile
    total_stages = Stage.objects.count()
    
    if student.current_stage <= total_stages:
        return HttpResponse("Gate Locked: গ্রাজুয়েশন সম্পন্ন না হওয়া পর্যন্ত সার্টিফিকেট পাওয়া যাবে না।", status=403)
    
    return render(request, 'workflow/student_certificate.html', {'student': student, 'date': timezone.now()})

# ==========================================
# ৩. সুপারভাইজার ও স্পেশালিস্ট গেটিং লজিক
# ==========================================
@login_required
def supervisor_dashboard(request):
    """সুপারভাইজার রিভিউ কিউ।"""
    if request.user.role != UserRole.LEAD_SUPERVISOR: return redirect('workflow:student_dashboard')
    pending_reviews = Submission.objects.filter(student__cluster__lead_supervisor=request.user, status=SubmissionStatus.SUBMITTED).order_by('-submitted_at')
    return render(request, 'supervisor_dashboard.html', {'pending_reviews': pending_reviews})

@login_required
def htmx_load_review_panel(request, submission_id):
    """রিভিউ প্যানেল ও ফাইল প্রিভিউ।"""
    submission = get_object_or_404(Submission, id=submission_id)
    return render(request, 'supervisor_review_partial.html', {'submission': submission})

@login_required
@transaction.atomic
def htmx_submit_verdict(request, submission_id):
    """সুপারভাইজার গেটিং লজিক উইথ গ্রাজুয়েশন হ্যান্ডলিং।"""
    if request.method == "POST":
        submission = get_object_or_404(Submission, id=submission_id)
        verdict = request.POST.get('verdict')
        student = submission.student
        
        ReviewFeedback.objects.create(
            submission=submission, reviewer=request.user, 
            inline_comments=request.POST.get('comments'), verdict=verdict,
            rubric_scores={"method": request.POST.get('score_method', 0)}
        )
        
        if verdict == 'APPROVED':
            submission.status = SubmissionStatus.APPROVED
            student.current_stage += 1
            student.save()
            
            # গ্রাজুয়েশন ট্রিগার চেক
            total_stages = Stage.objects.count()
            if student.current_stage > total_stages:
                student.enrollment_status = EnrollmentStatus.GRADUATED
                student.save()
                AuditLog.objects.create(user=request.user, action="STUDENT_GRADUATED", entity_id=student.id)
        else:
            submission.status = SubmissionStatus.REVISION_REQ
            
        submission.save()
        return HttpResponse('<div class="p-4 bg-emerald-600 text-white rounded-xl font-bold uppercase text-[10px]">Verdict Live!</div>')

@login_required
def specialist_dashboard(request):
    """মেথড স্পেশালিস্ট কিউ।"""
    if request.user.role not in [UserRole.METHOD_SPECIALIST, UserRole.WRITING_ADVISOR]:
        return redirect('workflow:student_dashboard')
    specialist_queue = Submission.objects.filter(status=SubmissionStatus.UNDER_REVIEW).order_by('-submitted_at')
    return render(request, 'specialist_dashboard.html', {'queue': specialist_queue})

@login_required
@transaction.atomic
def htmx_specialist_verdict(request, submission_id):
    """স্পেশালিস্ট রিভিউ ও অডিট ট্রেইল।"""
    if request.method == "POST":
        submission = get_object_or_404(Submission, id=submission_id)
        verdict = request.POST.get('verdict')
        student = submission.student
        
        ReviewFeedback.objects.create(
            submission=submission, reviewer=request.user,
            inline_comments=request.POST.get('comments'), verdict=verdict,
            rubric_scores={"score": request.POST.get('score', 0)}
        )

        if verdict == 'APPROVED':
            submission.status = SubmissionStatus.APPROVED
            student.current_stage += 1
            student.save()
        else:
            submission.status = SubmissionStatus.REVISION_REQ

        submission.save()
        AuditLog.objects.create(user=request.user, action=f"SPECIALIST_{verdict}_V{submission.version}", entity_id=submission.id)
        return HttpResponse('<div class="p-4 bg-blue-600 text-white rounded-xl font-black text-[10px] uppercase">Specialist Processed!</div>')

# ==========================================
# ৪. কমিউনিকেশন হাব (Contextual Chat)
# ==========================================
@login_required
def htmx_post_comment(request, submission_id):
    """সাবমিশনের ওপর সরাসরি ফিডব্যাক/চ্যাট মেসেজ।"""
    if request.method == "POST":
        submission = get_object_or_404(Submission, id=submission_id)
        content = request.POST.get('content')
        
        feedback = ReviewFeedback.objects.create(
            submission=submission, reviewer=request.user,
            inline_comments=content, verdict='COMMENT_ONLY'
        )
        
        AuditLog.objects.create(user=request.user, action="POSTED_COMMENT", entity_id=submission.id)
        return render(request, 'workflow/partials/single_comment.html', {'comment': feedback})

# ==========================================
# ৫. আর্টিফ্যাক্ট সাবমিশন ও LMS
# ==========================================
@login_required
@transaction.atomic
def htmx_submit_proposal(request):
    """ফাইল আপলোড উইথ ফিন্যান্সিয়াল গেটিং।"""
    if request.method == "POST":
        student = request.user.student_profile
        stage = Stage.objects.get(order_sequence=student.current_stage)

        # পেমেন্ট চেক (স্টেজ ৩ বা তার উপরে)
        if stage.order_sequence >= 3:
            paid = Payment.objects.filter(student=student, status=PaymentStatus.PAID).exists()
            if not paid:
                return HttpResponse('<p class="text-red-500 font-bold text-[10px]">GATE LOCKED: PAYMENT REQUIRED</p>', status=403)

        uploaded_file = request.FILES.get('artifact_file')
        if not uploaded_file: return HttpResponse("No File", status=400)
        
        timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
        file_path = default_storage.save(f'artifacts/student_{student.id}/s{stage.order_sequence}_{timestamp}.pdf', uploaded_file)
        file_url = default_storage.url(file_path)

        last_sub = Submission.objects.filter(student=student, stage=stage).order_by('-version').first()
        new_version = (last_sub.version + 1) if last_sub else 1

        sub = Submission.objects.create(student=student, stage=stage, file_url=file_url, version=new_version, status=SubmissionStatus.SUBMITTED)
        
        AuditLog.objects.create(user=request.user, action=f"UPLOAD_V{new_version}_STAGE_{stage.order_sequence}", entity_id=sub.id, ip_address=request.META.get('REMOTE_ADDR'))
        return HttpResponse(f'<div class="p-3 bg-blue-600 text-white rounded-xl font-black text-[10px]">v{new_version} Submitted!</div>')

@login_required
def lms_foundation(request):
    """লার্নিং মডিউল ও কুইজ ম্যাপ।"""
    student = request.user.student_profile
    modules = Module.objects.filter(stage__order_sequence=1).prefetch_related('questions').order_by('order')
    return render(request, 'workflow/lms_foundation.html', {'modules': modules})

@login_required
@transaction.atomic
def submit_quiz(request):
    """কুইজ গেটিং ও অটো-প্রোমোশন।"""
    if request.method == "POST":
        student = request.user.student_profile
        questions = QuizQuestion.objects.filter(module__stage__order_sequence=1)
        
        total_q = questions.count()
        correct = 0
        for q in questions:
            if request.POST.get(f'q_{q.id}') == q.correct_answer: correct += 1
        
        score = (correct / total_q * 100) if total_q > 0 else 100
        passed = score >= 80
        
        QuizAttempt.objects.create(student=student, score=score, passed=passed)
        if passed and student.current_stage == 1:
            student.current_stage = 2
            student.save()
            AuditLog.objects.create(user=request.user, action="QUIZ_PASSED", entity_id=student.id)
            
        return JsonResponse({'passed': passed, 'score': score})

@login_required
def esign_ethics_agreement(request):
    """এথিক্স ই-সাইন গেটিং।"""
    if request.method == "POST":
        student = request.user.student_profile
        ComplianceAgreement.objects.create(student=student, document_type="ETHICS", ip_signature=request.META.get('REMOTE_ADDR'))
        student.current_stage = 1
        student.save()
        response = HttpResponse("Signed")
        response['HX-Redirect'] = '/'
        return response