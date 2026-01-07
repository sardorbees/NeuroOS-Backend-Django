# audit/management/commands/prune_audit_logs.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from audit.models import AuditLog

class Command(BaseCommand):
    help = 'Delete audit logs older than 6 months'

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(days=180)
        deleted, _ = AuditLog.objects.filter(created_at__lt=cutoff).delete()
        self.stdout.write(f"Deleted {deleted} old audit logs")
