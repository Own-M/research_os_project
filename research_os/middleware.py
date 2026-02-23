from django.shortcuts import redirect
from django.urls import reverse
from users.models import UserRole
from academics.models import EnrollmentStatus

class RoleBasedAccessMiddleware:
    """
    সিকিউরিটি মিডলওয়্যার: স্পেশালিস্ট এবং অ্যাডভাইজারদের এক্সেস নিশ্চিত করা।
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            path = request.path
            role = request.user.role
            user = request.user

            # ১. পাথ প্রটেকশন: স্পেশালিস্ট পেজে অন্য কারো প্রবেশ নিষেধ
            if path.startswith('/specialist/') and role not in [UserRole.METHOD_SPECIALIST, UserRole.WRITING_ADVISOR]:
                return redirect('workflow:auth_dispatch')

            # ২. পাথ প্রটেকশন: সুপারভাইজার পেজে শুধুমাত্র সুপারভাইজার
            if path.startswith('/supervisor/') and role != UserRole.LEAD_SUPERVISOR:
                return redirect('workflow:auth_dispatch')

            # ৩. ডিরেক্টর পেজ প্রটেকশন
            if path.startswith('/director/') and role != UserRole.ADMIN and not user.is_superuser:
                return redirect('workflow:auth_dispatch')

        response = self.get_response(request)
        return response