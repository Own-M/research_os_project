import json
import requests
import uuid
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import FellowshipApplication, ApplicationStatus
from .utils import render_to_pdf

# ==========================================
# ১. স্মার্ট ল্যান্ডিং পেজ (With Auto-Redirect)
# ==========================================

def landing_page(request):
    """
    User logged in thakle tader role onujayi dashboard-e pathiye dibe.
    Nathakle public landing page dekhabe.
    """
    if request.user.is_authenticated:
        user_role = getattr(request.user, 'role', 'STUDENT')
        
        # Staff ba Lead Supervisor hole Admission Dashboard-e pathao
        if request.user.is_staff or request.user.is_superuser or user_role == 'LEAD_SUPERVISOR':
            return redirect('academics:admission_dashboard')
        
        # Student hole workflow dashboard-e pathao
        return redirect('workflow:student_dashboard')
        
    return render(request, 'landing_page.html')

def auth_check(request):
    """সিস্টেম স্ট্যাটাস এবং সেশন চেক করার এন্ডপয়েন্ট।"""
    if request.user.is_authenticated:
        return JsonResponse({
            "status": "authenticated",
            "user": request.user.username,
            "role": getattr(request.user, 'role', 'STUDENT')
        })
    return JsonResponse({"status": "unauthenticated"}, status=401)

# ==========================================
# ২. এআই মেরিট ইঞ্জিন (Gemini Integration)
# ==========================================

def calculate_merit_score(vision_text):
    """
    Gemini API ব্যবহার করে স্টুডেন্টের মেথডোলজি ভিশন এনালাইসিস করা।
    """
    api_key = "" # এনভায়রনমেন্ট থেকে অটো পাবে
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key={api_key}"
    
    prompt = f"""
    You are an Elite Research Admission Committee member. 
    Analyze this research vision: "{vision_text}"
    Return ONLY a JSON object with:
    - "score": (Integer between 0-100)
    - "reason": (Max 20 words summary)
    """
    
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            res_data = response.json()
            ai_output = json.loads(res_data['candidates'][0]['content']['parts'][0]['text'])
            return ai_output.get('score', 65), ai_output.get('reason', "Standard Alignment.")
    except Exception:
        pass
    return 70, "Manual review recommended due to engine latency."

# ==========================================
# ৩. ফেলোশিপ অ্যাপ্লিকেশন প্রসেসিং
# ==========================================

def submit_fellowship_application(request):
    """
    ল্যান্ডিং পেজ থেকে আসা আবেদন গ্রহণ এবং এআই স্কোরিং শুরু করা।
    """
    if request.method == "POST":
        full_name = request.POST.get('fullName')
        email = request.POST.get('email')
        vision = request.POST.get('researchVision')
        
        # ডাটাবেসে সেভ
        app = FellowshipApplication.objects.create(
            full_name=full_name,
            email=email,
            writing_sample_text=vision,
            status=ApplicationStatus.APPLIED
        )
        
        # এআই এনালিটিক্স ট্রিগার
        score, reason = calculate_merit_score(vision)
        app.overall_merit_score = score
        app.save()
        
        return JsonResponse({
            "status": "success", 
            "message": "Application Logged. Check dashboard for scoring.",
            "uuid": str(app.uuid)
        })
    return redirect('landing_page')

# ==========================================
# ৪. ডিরেক্টর কনসোল (Integrated Admin View)
# ==========================================

@login_required
def admission_dashboard(request):
    """
    অ্যাডমিন এবং লিড সুপারভাইজারদের জন্য ইন্টিগ্রেটেড ড্যাশবোর্ড।
    """
    user_role = getattr(request.user, 'role', '')
    
    # পারমিশন চেক আপডেট করা হয়েছে
    is_privileged = (
        request.user.is_staff or 
        request.user.is_superuser or 
        user_role == 'LEAD_SUPERVISOR' or 
        user_role == 'ADMIN'
    )
    
    if not is_privileged:
        return redirect('workflow:student_dashboard')
        
    applications = FellowshipApplication.objects.all().order_by('-overall_merit_score')
    
    stats = {
        'total': applications.count(),
        'shortlisted': applications.filter(status='SHORTLISTED').count(),
        'top_merit': applications.filter(overall_merit_score__gte=80).count()
    }
    
    return render(request, 'academics/admission_dashboard.html', {
        'applications': applications,
        'stats': stats
    })

@login_required
def htmx_update_app_status(request, app_id):
    """HTMX status update logic with styles."""
    app = get_object_or_404(FellowshipApplication, id=app_id)
    if request.method == "POST":
        new_status = request.POST.get('status')
        if new_status in ApplicationStatus.values:
            app.status = new_status
            app.save()
        
        bg_color = "bg-blue-50 text-blue-600"
        if new_status == "SHORTLISTED": bg_color = "bg-indigo-50 text-indigo-600"
        if new_status == "REJECTED": bg_color = "bg-rose-50 text-rose-600"
        
        return HttpResponse(f'<span class="px-3 py-1 {bg_color} rounded-lg font-bold text-[10px] uppercase border">{app.get_status_display()}</span>')

# ==========================================
# ৫. অফার লেটার ও ডকুমেন্ট জেনারেশন
# ==========================================

def view_offer_dashboard(request, app_uuid):
    """স্টুডেন্ট অফার পেজ।"""
    app = get_object_or_404(FellowshipApplication, uuid=app_uuid)
    return render(request, 'academics/view_offer.html', {
        'app': app,
        'deadline': app.applied_at + timezone.timedelta(days=7)
    })

def download_offer_pdf(request, app_uuid):
    """পিডিএফ জেনারেশন।"""
    app = get_object_or_404(FellowshipApplication, uuid=app_uuid)
    data = {
        'app': app,
        'date': timezone.now(),
        'deadline': timezone.now() + timezone.timedelta(days=7),
    }
    pdf = render_to_pdf('academics/offer_letter_pdf.html', data)
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        filename = f"Offer_Letter_{app.full_name.replace(' ', '_')}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    return HttpResponse("Error generating document.", status=500)