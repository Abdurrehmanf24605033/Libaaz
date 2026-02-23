"""
Order signals for inventory automation.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order


@receiver(post_save, sender=Order)
def order_status_changed(sender, instance, created, **kwargs):
    """
    When order status becomes Cancelled and order was paid,
    release stock back for all OrderProducts that had inventory reserved.
    """
    if not instance.is_ordered:
        return
    if instance.status != "Cancelled":
        return

    from store.services.inventory import release_stock_for_order
    release_stock_for_order(instance)
