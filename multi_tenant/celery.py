import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'multi_tenant.settings')

app = Celery('multi_tenant')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()