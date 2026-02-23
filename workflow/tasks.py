from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from users.models import User

@shared_task
def send_workflow_email(user_id, subject, message):
    """
    ওয়ার্কফ্লোর যেকোনো আপডেটের জন্য জেনেরিক ইমেইল টাস্ক।
    এটি ডাটাবেস থেকে ইউজার খুঁজে ইমেইল পাঠায়।
    """
    try:
        user = User.objects.get(id=user_id)
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        return f"Email successfully sent to {user.email}"
    except User.DoesNotExist:
        return f"Error: User with ID {user_id} not found."
    except Exception as e:
        return f"Unexpected Error: {str(e)}"

@shared_task
def notify_supervisor_new_submission(supervisor_id, student_name, stage_name):
    """
    স্টুডেন্ট নতুন কোনো মাইলস্টোন বা ফাইল জমা দিলে সুপারভাইজারকে অ্যালার্ট পাঠানো।
    """
    subject = f"🔔 New Submission Alert: {student_name}"
    message = (
        f"Hello,\n\n"
        f"Student {student_name} has just submitted an artifact for '{stage_name}'.\n"
        f"Please log in to your Supervisor Console to review and provide feedback.\n\n"
        f"Best regards,\n"
        f"Research OS Automation Engine"
    )
    return send_workflow_email(supervisor_id, subject, message)

@shared_task
def notify_student_verdict(student_id, verdict, stage_name):
    """
    সুপারভাইজার রিভিউ দেওয়ার পর স্টুডেন্টকে সিদ্ধান্তের কথা জানানো।
    এটি গেট আনলক হওয়ার খবরের জন্য ব্যবহৃত হয়।
    """
    subject = f"📝 Update on your {stage_name} Submission"
    
    # সিদ্ধান্তের ওপর ভিত্তি করে মেসেজ ডাইনামিক করা
    if verdict == 'APPROVED':
        status_text = "APPROVED ✅"
        instruction = "Congratulations! The next research stage has been unlocked for you."
    else:
        status_text = "REVISION REQUIRED ⚠️"
        instruction = "Your supervisor has requested some changes. Please check the feedback and resubmit."

    message = (
        f"Hello,\n\n"
        f"Your submission for '{stage_name}' has been reviewed.\n"
        f"Verdict: {status_text}\n\n"
        f"{instruction}\n\n"
        f"Login to your dashboard to see detailed rubric scores and comments.\n\n"
        f"Best regards,\n"
        f"Research OS Infrastructure"
    )
    return send_workflow_email(student_id, subject, message)

@shared_task
def notify_supervisor_of_progression(supervisor_id, student_name):
    """
    স্টুডেন্ট ফাউন্ডেশন কুইজ (Stage 1) পাস করলে সুপারভাইজারকে জানানো।
    """
    subject = f"🚀 Student Milestone: {student_name} Unlocked Stage 2"
    message = (
        f"Hello,\n\n"
        f"Student {student_name} has successfully passed the Research Foundation Quiz.\n"
        f"They have been automatically promoted to Stage 2: Proposal Development.\n\n"
        f"Best regards,\n"
        f"Research OS Intelligence Engine"
    )
    return send_workflow_email(supervisor_id, subject, message)