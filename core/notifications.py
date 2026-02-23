"""
Notification service for Libaaz.
Blueprint Section 11: Notification & Communication System.
Modular email/SMS sending for order confirmations, shipping updates, low-stock alerts.
"""
import logging
from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def _log_notification(recipient, subject, channel, status, error=None):
    """Log notification to DB for audit trail."""
    try:
        from core.models import NotificationLog
        NotificationLog.objects.create(
            recipient=recipient,
            subject=subject[:200] if subject else "",
            channel=channel,
            status=status,
            error_message=str(error)[:500] if error else "",
        )
    except Exception as e:
        logger.warning("Could not log notification: %s", e)


def send_email(to_emails, subject, body_html=None, body_text=None):
    """
    Send email. Uses Django's EmailMessage.
    to_emails: str or list of str.
    """
    if not to_emails:
        return False
    if isinstance(to_emails, str):
        to_emails = [to_emails]
    to_emails = [e for e in to_emails if e]
    if not to_emails:
        return False

    if not getattr(settings, "EMAIL_HOST", None) or not settings.EMAIL_HOST:
        logger.warning("Email not configured; skipping send to %s", to_emails)
        _log_notification(to_emails[0], subject, "email", "skipped", "EMAIL_HOST not configured")
        return False

    try:
        body = body_html or body_text or ""
        msg = EmailMessage(
            subject=subject,
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL or "noreply@libaaz.com",
            to=to_emails,
        )
        if body_html:
            msg.content_subtype = "html"
        msg.send(fail_silently=False)
        _log_notification(to_emails[0], subject, "email", "sent")
        return True
    except Exception as e:
        logger.exception("Failed to send email to %s: %s", to_emails, e)
        _log_notification(to_emails[0], subject, "email", "failed", e)
        return False


def notify_order_confirmation(order, user=None):
    """Order confirmation email after payment/placement."""
    email = (user and getattr(user, "email", None)) or (order and order.email) or None
    if not email:
        return False
    try:
        ctx = {"user": user or order, "order": order}
        body = render_to_string("orders/order_recieved_email.html", ctx)
        return send_email(email, "Thank you for your order!", body_html=body)
    except Exception as e:
        logger.exception("Order confirmation email failed: %s", e)
        return False


def notify_order_status_update(order, new_status, user=None):
    """Shipping/status update email."""
    email = (user and getattr(user, "email", None)) or (order and order.email) or None
    if not email:
        return False
    try:
        ctx = {"order": order, "new_status": new_status, "user": user or order}
        body = render_to_string("core/emails/order_status_update.html", ctx)
        return send_email(email, f"Order {order.order_number} – {new_status}", body_html=body)
    except Exception as e:
        logger.exception("Order status email failed: %s", e)
        return False


def notify_low_stock(product, admin_emails=None):
    """Low-stock alert to admin emails."""
    if not admin_emails:
        try:
            from accounts.models import Account
            admin_emails = list(
                Account.objects.filter(role=Account.Role.ADMIN, is_active=True)
                .values_list("email", flat=True)
            )
            if not admin_emails:
                admin_emails = [settings.DEFAULT_FROM_EMAIL] if settings.DEFAULT_FROM_EMAIL else []
        except Exception:
            admin_emails = []
    if not admin_emails:
        return False
    try:
        ctx = {"product": product, "stock": product.stock, "threshold": product.low_stock_threshold}
        body = render_to_string("core/emails/low_stock_alert.html", ctx)
        return send_email(admin_emails, f"Low stock: {product.product_name}", body_html=body)
    except Exception as e:
        logger.exception("Low-stock email failed: %s", e)
        return False


def send_sms(phone, message):
    """
    SMS placeholder. Integrate with Twilio/similar when needed.
    """
    logger.info("SMS (stub): to=%s msg=%s", phone, message[:50])
    _log_notification(phone, message[:50], "sms", "stub")
    return False
