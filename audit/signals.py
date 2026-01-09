from django.db.models.signals import post_save
from django.dispatch import receiver
from audit.models import AuditLog
from tasks.models import Task  # обязательно правильное имя приложения
from wallet.models import Withdrawal, Ledger

def log_audit(user, action_type, meta):
    import json
    # Ensure meta is JSON-serializable (converts UUIDs to strings)
    meta_json = json.loads(json.dumps(meta, default=str))
    AuditLog.objects.create(user=user, action_type=action_type, meta=meta_json)

@receiver(post_save, sender=Task)
def task_post_save(sender, instance, created, **kwargs):
    user = getattr(instance, 'assigned_to', None)
    log_audit(
        user=user,
        action_type='task',
        meta={
            'task_id': instance.id,
            'title': instance.title,
            'status': getattr(instance, 'status', 'unknown'),
            'action': 'created' if created else 'updated'
        }
    )
