from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import UserRole, AuditLog # AuditLog ইমপোর্ট করা হলো

@login_required
def auth_dispatch(request):
    """
    Fixed Identity Dispatcher: লগইন করার পর ইউজারকে তার নির্দিষ্ট রোলে পাঠানো।
    Intelligence: এখন এটি প্রতিটি সাকসেসফুল লগইন অডিট লগে রেকর্ড করে।
    """
    user = request.user
    
    # অডিট লগ: সেশন স্টার্ট রেকর্ড করা
    AuditLog.objects.create(
        user=user,
        action="USER_LOGIN_SUCCESS",
        entity_type="User",
        entity_id=user.id,
        ip_address=request.META.get('REMOTE_ADDR')
    )
    
    # ১. ভেরিফিকেশন চেক: ইউজার যদি এখনো ভেরিফাইড না হয়
    if not user.is_verified:
        return redirect('workflow:verification_pending')
    
    # ২. অ্যাডমিন / সুপারইউজার রিডাইরেকশন
    if user.role == UserRole.ADMIN or user.is_superuser:
        return redirect('workflow:admin_dashboard')
    
    # ৩. সুপারভাইজার রিডাইরেকশন
    if user.role == UserRole.LEAD_SUPERVISOR:
        return redirect('workflow:supervisor_dashboard')

    # ৪. মেথড স্পেশালিস্ট এবং রাইটিং অ্যাডভাইজার রিডাইরেকশন
    if user.role in [UserRole.METHOD_SPECIALIST, UserRole.WRITING_ADVISOR]:
        return redirect('workflow:specialist_dashboard')
    
    # ৫. স্টুডেন্ট প্রোফাইল চেক এবং রিডাইরেকশন
    if user.role == UserRole.STUDENT:
        try:
            profile = getattr(user, 'student_profile', None)
            
            # প্রোফাইল না থাকলে এরর পেজ
            if not profile:
                return render(request, 'registration/verification_pending.html', {
                    'error': 'আপনার স্টুডেন্ট প্রোফাইলটি এখনো তৈরি করা হয়নি। অ্যাডমিনের সাথে যোগাযোগ করুন।'
                })

            # এথিক্স গেট চেক (Stage 0): এগ্রিমেন্ট সাইন না করলে এথিক্স পেজে পাঠানো হবে
            if profile.current_stage == 0:
                return render(request, 'onboarding/ethics_agreement.html')
            
            # সবকিছু ঠিক থাকলে স্টুডেন্ট ড্যাশবোর্ড
            return redirect('workflow:student_dashboard')
            
        except Exception:
            return redirect('login')

    # ডিফল্ট হিসেবে লগইন পেজ
    return redirect('login')

@login_required
def verification_pending(request):
    """ভেরিফিকেশন পেন্ডিং পেজ রেন্ডার করার জন্য"""
    return render(request, 'registration/verification_pending.html')