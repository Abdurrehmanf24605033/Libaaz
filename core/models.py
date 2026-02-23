from django.db import models
from django.utils import timezone


class Coupon(models.Model):
    """Discount / coupon codes for orders."""
    TYPE_PERCENT = "percent"
    TYPE_FIXED = "fixed"
    TYPE_CHOICES = (
        (TYPE_PERCENT, "Percentage"),
        (TYPE_FIXED, "Fixed amount"),
    )

    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_PERCENT)
    value = models.DecimalField(max_digits=10, decimal_places=2, help_text="Percent (0-100) or fixed amount")
    min_purchase = models.DecimalField(max_digits=12, decimal_places=2, default=0, null=True, blank=True)
    expiry_date = models.DateTimeField(null=True, blank=True)
    usage_limit = models.PositiveIntegerField(null=True, blank=True, help_text="Max number of uses; null = unlimited")
    used_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "coupon"
        verbose_name_plural = "coupons"
        indexes = [
            models.Index(fields=["is_active"]),
            models.Index(fields=["expiry_date"]),
        ]

    def __str__(self):
        return self.code

    def is_valid(self):
        if not self.is_active:
            return False
        if self.expiry_date and self.expiry_date < timezone.now():
            return False
        if self.usage_limit is not None and self.used_count >= self.usage_limit:
            return False
        return True


class Setting(models.Model):
    """Site-wide key-value settings (currency, timezone, store, payment, shipping, notifications)."""
    key = models.CharField(max_length=100, unique=True, db_index=True)
    value = models.TextField(blank=True)
    description = models.CharField(max_length=255, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("key",)
        verbose_name = "setting"
        verbose_name_plural = "settings"

    def __str__(self):
        return self.key


class ActivityLog(models.Model):
    """Audit log for sensitive operations (order edit, user change, etc.)."""
    user = models.ForeignKey(
        "accounts.Account",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activity_logs",
    )
    action = models.CharField(max_length=50)  # order_status_change, user_edit, etc.
    resource = models.CharField(max_length=50)  # order, user, product
    resource_id = models.CharField(max_length=100, blank=True)
    details = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["action"]),
            models.Index(fields=["created_at"]),
        ]


class NotificationLog(models.Model):
    """Audit log of sent notifications (email, SMS)."""
    CHANNEL_EMAIL = "email"
    CHANNEL_SMS = "sms"
    CHANNEL_CHOICES = ((CHANNEL_EMAIL, "Email"), (CHANNEL_SMS, "SMS"))

    recipient = models.CharField(max_length=255)
    subject = models.CharField(max_length=200, blank=True)
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES)
    status = models.CharField(max_length=20)  # sent, failed, skipped, stub
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [models.Index(fields=["channel"]), models.Index(fields=["created_at"])]
