from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .models import Submission, SubmissionStatus, StudentProfile, AuditLog, User

# ==========================================
# 1. ACCOUNT & IDENTITY TASKS
# ==========================================

@shared_task
def send_account_verification_email(user_email, user_name):
    """
    ইউজার অ্যাকাউন্ট ভেরিফাইড হলে এই টাস্কটি একটি প্রফেশনাল ইমেইল পাঠায়।
    প্রোডাকশনে এটি SendGrid বা AWS SES এর মাধ্যমে পাঠানো হবে।
    """
    subject = "Your Research OS Account is Now Verified! 🚀"
    from_email = settings.DEFAULT_FROM_EMAIL
    
    # HTML কনটেন্ট (প্রোডাকশনে এটি আলাদা .html টেমপ্লেট থেকে লোড করা হবে)
    html_content = f"""
    <div style="font-family: sans-serif; color: #334155; max-width: 600px; margin: auto; padding: 20px; border: 1px solid #e2e8f0; border-radius: 12px;">
        <h2 style="color: #2563eb;">Welcome to Research OS, {user_name}!</h2>
        <p>We are pleased to inform you that your researcher account has been officially <strong>verified</strong>.</p>
        <p>You now have full access to your research workspace, where you can:</p>
        <ul>
            <li>Submit research milestones and artifacts.</li>
            <li>Connect with your Lead Supervisor.</li>
            <li>Track your progress through our gated workflow.</li>
        </ul>
        <div style="margin-top: 30px; padding: 15px; background-color: #f8fafc; border-radius: 8px; text-align: center;">
            <a href="http://127.0.0.1:8000/accounts/login/" style="background-color: #2563eb; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; font-weight: bold;">Login to Your Dashboard</a>
        </div>
        <p style="margin-top: 30px; font-size: 12px; color: #94a3b8;">
            If you have any questions, please reply to this email. <br>
            &copy; 2026 Research OS South Asia Infrastructure.
        </p>
    </div>
    """
    
    text_content = strip_tags(html_content) # Plain text fallback
    
    try:
        msg = EmailMultiAlternatives(subject, text_content, from_email, [user_email])
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        return f"Verification email sent to {user_email}"
    except Exception as e:
        return f"Failed to send email to {user_email}: {str(e)}"

# ==========================================
# 2. WORKFLOW EVENT-TRIGGERED TASKS
# ==========================================

@shared_task
def send_review_notification_email(student_email, verdict, stage_name):
    """
    সুপারভাইজার 'Approve' বা 'Revision' দিলে তাৎক্ষণিকভাবে ট্রিগার হয়।
    """
    subject = f"Research OS: Update on your {stage_name} submission"
    
    if verdict == 'APPROVED':
        message = f"Congratulations! Your submission for {stage_name} has been APPROVED. The next stage is now unlocked in your workspace."
    else:
        message = f"Your submission for {stage_name} requires REVISION. Please check the supervisor's rubric feedback on your dashboard and submit v2."
        
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[student_email],
        fail_silently=False,
    )
    return f"Email sent to {student_email} for verdict: {verdict}"


# ==========================================
# 3. PERIODIC CRON JOBS (SLA & Risk Monitoring)
# ==========================================

@shared_task
def check_student_deadlines_and_flag_risk():
    """
    প্রতি রাতে চলে। ১৪ দিনের বেশি কোনো স্টেজে আটকে থাকা স্টুডেন্টদের ফ্ল্যাগ করে।
    """
    risk_threshold_date = timezone.now() - timedelta(days=14)
    stuck_submissions = Submission.objects.filter(
        status__in=[SubmissionStatus.DRAFT, SubmissionStatus.REVISION_REQ],
        submitted_at__lte=risk_threshold_date
    )
    
    flagged_count = 0
    for sub in stuck_submissions:
        student = sub.student
        AuditLog.objects.create(
            user=None,
            action=f"SYSTEM_ALERT: Student {student.user.email} is stuck at {sub.stage.name} for > 14 days.",
            entity_type="StudentProfile",
            entity_id=student.id
        )
        
        supervisor_email = student.cluster.lead_supervisor.email
        send_mail(
            subject=f"⚠️ Action Required: Student at Risk in {student.cluster.name}",
            message=f"Student {student.user.email} has not made progress on {sub.stage.name} for over 14 days. Please intervene.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[supervisor_email],
            fail_silently=True,
        )
        flagged_count += 1
    return f"Risk Scan Complete. Flagged {flagged_count} students."


@shared_task
def check_supervisor_sla_breach():
    
    sla_threshold_date = timezone.now() - timedelta(days=3)
    delayed_reviews = Submission.objects.filter(
        status=SubmissionStatus.SUBMITTED,
        submitted_at__lte=sla_threshold_date
    )
    
    breach_count = 0
    for sub in delayed_reviews:
        supervisor = sub.student.cluster.lead_supervisor
        AuditLog.objects.create(
            user=supervisor, 
            action=f"SLA_BREACH: Review delayed for {sub.student.user.email} at {sub.stage.name}",
            entity_type="Submission",
            entity_id=sub.id
        )
        
        send_mail(
            subject=f"⏰ Pending Review Reminder: {sub.student.user.email}",
            message=f"You have a pending review for {sub.stage.name} that has breached the 72-hour SLA. Please clear your queue.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[supervisor.email],
            fail_silently=True,
        )
        breach_count += 1
    return f"SLA Scan Complete. Found {breach_count} delayed reviews."