from celery import shared_task
import os
import time

@shared_task(bind=True, max_retries=3)
def process_research_paper(self, paper_id, file_path):
    # টাস্কের ভেতরে মডেল ইম্পোর্ট করা নিরাপদ
    from .models import ResearchPaper
    
    try:
        if not os.path.exists(file_path):
            return f"Error: File not found at {file_path}"

        # সিমুলেটেড প্রসেসিং
        time.sleep(2) 
        
        paper = ResearchPaper.objects.get(id=paper_id)
        # এখানে পরে আমরা Gemini AI এর লজিক বসাবো
        paper.summary = "Summary generated for " + os.path.basename(file_path)
        paper.is_processed = True
        paper.save()
        
        return f"Paper {paper_id} processed successfully."
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)