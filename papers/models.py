from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

# মনে রাখবেন: এখানে 'from .models import ResearchPaper' লিখবেন না।
# কারণ আপনি এই ফাইলটির ভেতরেই আছেন।

class ResearchPaper(models.Model):
    title = models.CharField(max_length=255, blank=True, null=True)
    # ফিক্সড: 'upload_to' ব্যবহার করা হয়েছে
    file = models.FileField(upload_to='research_papers/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_processed = models.BooleanField(default=False)
    summary = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.title if self.title else f"Paper {self.id}"

    class Meta:
        verbose_name = "Research Paper"
        verbose_name_plural = "Research Papers"

# সিগন্যাল হ্যান্ডলার: সার্কুলার ইম্পোর্ট এড়াতে টাস্কটি ফাংশনের ভেতরে ইম্পোর্ট করা হয়েছে
@receiver(post_save, sender=ResearchPaper)
def trigger_paper_processing(sender, instance, created, **kwargs):
    if created:
        try:
            # ফাংশনের ভেতরে ইম্পোর্ট করলে সার্কুলার এরর হয় না
            from .tasks import process_research_paper
            process_research_paper.delay(instance.id, instance.file.path)
        except ImportError:
            print("Celery task 'process_research_paper' not found. Make sure tasks.py exists.")