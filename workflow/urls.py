from django.urls import path
from users.views import auth_dispatch, verification_pending
from . import views

app_name = 'workflow'

urlpatterns = [
    # Auth & Routing
    path('auth-check/', auth_dispatch, name='auth_dispatch'),
    path('verification-pending/', verification_pending, name='verification_pending'),

    # Main Workspaces (Dashboards)
    path('', views.student_dashboard, name='student_dashboard'),
    path('supervisor/', views.supervisor_dashboard, name='supervisor_dashboard'),
    path('director/', views.admin_dashboard, name='admin_dashboard'),
    
    # নতুন: মেথড স্পেশালিস্ট ড্যাশবোর্ড (এটি মিসিং ছিল)
    path('specialist/', views.specialist_dashboard, name='specialist_dashboard'),
    
    # পারফরম্যান্স রিপোর্ট কার্ড
    path('my-performance/', views.student_report_card, name='student_report_card'),

    # Artifacts & HTMX
    path('api/load-review/<int:submission_id>/', views.htmx_load_review_panel, name='htmx_load_review'),
    path('api/verdict/<int:submission_id>/', views.htmx_submit_verdict, name='api_submit_verdict'),
    path('api/specialist-verdict/<int:submission_id>/', views.htmx_specialist_verdict, name='api_specialist_verdict'),
    path('api/submit-proposal/', views.htmx_submit_proposal, name='htmx_submit_proposal'),
    path('api/artifact-history/', views.htmx_artifact_history, name='htmx_artifact_history'),
    
    # Onboarding & LMS
    path('api/esign-ethics/', views.esign_ethics_agreement, name='esign_ethics'),
    path('lms/foundation/', views.lms_foundation, name='lms_foundation'),
    path('api/submit-quiz/', views.submit_quiz, name='api_submit_quiz'),
]