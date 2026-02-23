import json
import logging
import requests
import time
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import ResearchPaper

logger = logging.getLogger(__name__)

def dashboard_view(request):
    """
    Dashboard-e shob paper-er list dekhabe.
    """
    papers = ResearchPaper.objects.all().order_by('-uploaded_at')
    return render(request, 'papers/dashboard.html', {'papers': papers})

def paper_detail(request, pk):
    """
    Paper-er summary ebong chat interface dekhabe.
    """
    paper = get_object_or_404(ResearchPaper, pk=pk)
    return render(request, 'papers/paper_detail.html', {'paper': paper})

def upload_paper(request):
    """
    Nothun research paper upload korar logic.
    """
    if request.method == 'POST':
        title = request.POST.get('title')
        file = request.FILES.get('file')
        if file:
            paper = ResearchPaper.objects.create(
                title=title if title else file.name,
                file=file
            )
            # 'redirect' ekhon import kora ache, tai error hobe na
            return redirect('dashboard')
    return render(request, 'papers/upload_paper.html')

@csrf_exempt
def chat_with_paper(request, pk):
    """
    Gemini AI-er shathe paper niye chat korar endpoint.
    Retry logic add kora hoyeche connection failure handle korar jonno.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_query = data.get('message')
            paper = get_object_or_404(ResearchPaper, pk=pk)
            
            # API Setup
            const_api_key = "" 
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key={const_api_key}"
            
            # Prompt context preparation
            context = f"Context from research paper: {paper.summary}\n\nQuestion: {user_query}"
            payload = {
                "contents": [{
                    "parts": [{ "text": context }]
                }]
            }
            
            # Exponential Backoff Retry (Max 5 times)
            max_retries = 5
            for i in range(max_retries):
                try:
                    response = requests.post(url, json=payload, timeout=30)
                    
                    if response.status_code == 200:
                        result = response.json()
                        ai_response = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', 'Sorry, I couldn\'t find an answer.')
                        return JsonResponse({'status': 'success', 'response': ai_response})
                    
                    if response.status_code in [429, 500, 503]:
                        time.sleep(2 ** i)
                    else:
                        break
                except requests.exceptions.RequestException:
                    time.sleep(2 ** i)

            return JsonResponse({'status': 'error', 'message': 'AI service busy. Please try again later.'}, status=503)
                
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return JsonResponse({'status': 'error', 'message': 'Internal server error'}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)