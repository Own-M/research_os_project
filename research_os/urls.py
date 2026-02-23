from django.contrib import admin
from django.urls import path, include
from academics import views as academic_views  # এই লাইনটি ইম্পোর্ট করা জরুরি

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # মেইন ল্যান্ডিং পেজ (Root URL)
    path('', academic_views.landing_page, name='landing_page'), 
    
    # অন্যান্য অ্যাপের ইউআরএল
    path('academics/', include('academics.urls')),
    path('papers/', include('papers.urls')),
    path('workflow/', include('workflow.urls')),
    
    # অথেনটিকেশন (লগইন/লগআউট)
    path('accounts/', include('django.contrib.auth.urls')),
    path('auth-check/', academic_views.auth_check, name='auth_check'),
]