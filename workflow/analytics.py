from django.db.models import Count, Sum
from academics.models import StudentProfile, EnrollmentStatus
from core.models import Payment, PaymentStatus
from .models import Stage, Submission, SubmissionStatus

def get_system_stats():
    """ডাটাবেস থেকে রিয়েল-টাইম এনালিটিক্স জেনারেট করে।"""
    total_students = StudentProfile.objects.filter(enrollment_status=EnrollmentStatus.ENROLLED).count()
    total_revenue = Payment.objects.filter(status=PaymentStatus.PAID).aggregate(Sum('amount'))['amount__sum'] or 0
    approved_proposals = Submission.objects.filter(stage__order_sequence=2, status=SubmissionStatus.APPROVED).count()

    stages = Stage.objects.all().order_by('order_sequence')
    funnel_data = []
    
    for stage in stages:
        count = StudentProfile.objects.filter(current_stage=stage.order_sequence).count()
        percentage = (count / total_students * 100) if total_students > 0 else 0
        funnel_data.append({
            'name': stage.name,
            'count': count,
            'percentage': round(percentage, 1),
            'order': stage.order_sequence
        })
    
    return {
        'total_students': total_students,
        'total_revenue': total_revenue,
        'approved_proposals': approved_proposals,
        'funnel': funnel_data
    }