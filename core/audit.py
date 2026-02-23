"""
Activity logging for sensitive operations.
Blueprint Section 16: Security Hardening - activity logging.
"""
import logging
from django.utils import timezone

logger = logging.getLogger(__name__)


def log_activity(user, action, resource, resource_id=None, details=None, ip=None):
    """
    Log sensitive admin/customer actions for audit trail.
    """
    try:
        from core.models import ActivityLog
        ActivityLog.objects.create(
            user=user,
            action=action,
            resource=resource,
            resource_id=str(resource_id)[:100] if resource_id else "",
            details=(str(details) or "")[:500],
            ip_address=(ip or "")[:45],
        )
    except Exception as e:
        logger.warning("Activity log failed: %s", e)
