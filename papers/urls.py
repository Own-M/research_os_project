from django.urls import path
from . import views

# Namespace register korar jonno app_name define kora hoyeche
app_name = 'papers'

urlpatterns = [
    # Main Research Dashboard (Paper List dekhabe)
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # Paper Detail Page (AI Summary, Chat, ebong Citations-er jonno)
    path('paper/<int:pk>/', views.paper_detail, name='paper_detail'),
    
    # Notun Research Paper Upload korar page
    path('upload/', views.upload_paper, name='upload_paper'),
    
    # AI Chat Assistant-er shathe kotha bolar endpoint
    path('paper/<int:pk>/chat/', views.chat_with_paper, name='chat_with_paper'),
]