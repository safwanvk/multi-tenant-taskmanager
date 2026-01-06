from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_in, user_logged_out
from .models import AuditLog
from tasks.models import Task
from projects.models import Project
from django.utils import timezone

def get_changes(old_instance, new_instance):
    changes = {}
    if old_instance:
        for field in new_instance._meta.fields:
            field_name = field.name
            old_value = getattr(old_instance, field_name, None)
            new_value = getattr(new_instance, field_name, None)
            if old_value != new_value:
                changes[field_name] = {"old": old_value, "new": new_value}
    else:
        for field in new_instance._meta.fields:
            field_name = field.name
            changes[field_name] = {"old": None, "new": getattr(new_instance, field_name, None)}
    return changes

# Store old instance before save
@receiver(pre_save, sender=Task)
@receiver(pre_save, sender=Project)
def pre_save_instance(sender, instance, **kwargs):
    if instance.id:
        # Save old instance for comparison
        instance._old_instance = sender.objects.get(id=instance.id)

# After save, log create/update
@receiver(post_save, sender=Task)
@receiver(post_save, sender=Project)
def post_save_instance(sender, instance, created, **kwargs):
    user = getattr(instance, '_current_user', None)
    ip_address = getattr(instance, '_ip_address', None)
    if not user:
        return

    action = 'create' if created else 'update'
    old_instance = getattr(instance, '_old_instance', None)
    changes = get_changes(old_instance, instance)

    if changes:
        AuditLog.objects.create(
            organization=user.organization,
            user=user,
            action=action,
            model_name=sender.__name__,
            object_id=instance.id,
            changes=changes,
            ip_address=ip_address,
            timestamp=timezone.now()
        )

# Log delete
@receiver(post_delete, sender=Task)
@receiver(post_delete, sender=Project)
def post_delete_instance(sender, instance, **kwargs):
    user = getattr(instance, '_current_user', None)
    ip_address = getattr(instance, '_ip_address', None)
    if not user:
        return

    AuditLog.objects.create(
        organization=user.organization,
        user=user,
        action='delete',
        model_name=sender.__name__,
        object_id=instance.id,
        changes={},  # optional snapshot
        ip_address=ip_address,
        timestamp=timezone.now()
    )

# Login/logout signals
@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    ip_address = request.META.get('REMOTE_ADDR')
    AuditLog.objects.create(
        organization=user.organization,
        user=user,
        action='login',
        model_name='User',
        object_id=user.id,
        changes={},
        ip_address=ip_address,
        timestamp=timezone.now()
    )

@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    ip_address = request.META.get('REMOTE_ADDR')
    AuditLog.objects.create(
        organization=user.organization,
        user=user,
        action='logout',
        model_name='User',
        object_id=user.id,
        changes={},
        ip_address=ip_address,
        timestamp=timezone.now()
    )
