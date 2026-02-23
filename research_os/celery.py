# Research OS Celery Core Config
import os
from celery import Celery

# Default Django settings module set kora hocche
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'research_os.settings')

app = Celery('research_os')

# Settings file theke 'CELERY' prefix thaka config gula nibe
app.config_from_object('django.conf:settings', namespace='CELERY')

# Shob app theke tasks.py file auto-detect korbe
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')