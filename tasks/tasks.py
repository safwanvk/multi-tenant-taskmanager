from celery import shared_task
from core.models import AuditLog
import csv, json
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile

@shared_task
def export_audit_logs_task(user_id, org_id, filename='audit_logs.csv'):
    from core.models import User, Organization
    user = User.objects.get(id=user_id)
    org = None
    if org_id:
        from core.models import Organization
        org = Organization.objects.get(id=org_id)

    # Filter logs
    if user.role == 'admin' and not org:
        logs = AuditLog.objects.all().order_by('-timestamp')
    else:
        logs = AuditLog.objects.filter(organization=org).order_by('-timestamp')

    # Create CSV content
    csv_content = "organization,user,action,model,object_id,changes,ip_address,timestamp\n"
    for log in logs:
        csv_content += f'{log.organization.name},{log.user.username},{log.action},{log.model_name},{log.object_id},"{json.dumps(log.changes)}",{log.ip_address},{log.timestamp}\n'

    # Save to default storage (media folder)
    path = default_storage.save(filename, ContentFile(csv_content.encode('utf-8')))
    return path