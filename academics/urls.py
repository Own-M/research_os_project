from django.urls import path
from . import views

app_name = 'academics'

urlpatterns = [
    # ১. অ্যাপ্লিকেশন সিস্টেম (ল্যান্ডিং পেজ থেকে ফর্ম সাবমিট করার জন্য)
    # অ্যাক্সেস: আপনার মেইন ডোমেইন বা http://127.0.0.1:8000/ এ গিয়ে ফর্ম ফিলাপ করুন।
    path('apply/', views.submit_fellowship_application, name='submit_application'),
    
    # ২. অ্যাডমিন/ডিরেক্টর ড্যাশবোর্ড (যেখানে সব অ্যাপ্লিকেশন জমা হয়)
    # অ্যাক্সেস: http://127.0.0.1:8000/academics/admissions/
    path('admissions/', views.admission_dashboard, name='admission_dashboard'),
    
    # ৩. ড্যাশবোর্ড থেকে রিয়েল-টাইম স্ট্যাটাস আপডেট (HTMX)
    path('update-status/<int:app_id>/', views.htmx_update_app_status, name='htmx_update_status'),
    
    # ৪. স্টুডেন্ট অফার লেটার কনসোল (ইন্টারেক্টিভ ভিউ)
    # অ্যাক্সেস: http://127.0.0.1:8000/academics/fellowship/offer/<uuid>/
    # (নোট: <uuid> এর জায়গায় ডাটাবেস বা অ্যাডমিন প্যানেল থেকে পাওয়া ইউনিক কোডটি বসাতে হবে)
    path('fellowship/offer/<uuid:app_uuid>/', views.view_offer_dashboard, name='view_offer'),
    
    # ৫. অফার লেটার PDF ডাউনলোড লিংক
    # অ্যাক্সেস: http://127.0.0.1:8000/academics/fellowship/offer/<uuid>/download/
    path('fellowship/offer/<uuid:app_uuid>/download/', views.download_offer_pdf, name='download_offer_pdf'),
]