"""
Inventory automation service.
Blueprint Section 8: Advanced Inventory Automation.
- Stock decrease on order placement
- Stock increase on order cancellation/return
- Low-stock detection (threshold-based)
"""
import logging
from django.db import transaction

logger = logging.getLogger(__name__)


def decrease_stock(product, quantity, order_number=None):
    """
    Decrease product stock. Called when order is confirmed.
    Triggers low-stock alert if stock falls at or below threshold.
    """
    with transaction.atomic():
        product.refresh_from_db()
        new_stock = max(0, product.stock - quantity)
        product.stock = new_stock
        product.save(update_fields=["stock"])

    logger.info("Stock decreased: product=%s qty=%s new_stock=%s order=%s",
                product.id, quantity, new_stock, order_number or "")

    # Low-stock alert when stock crosses threshold
    threshold = getattr(product, "low_stock_threshold", 5) or 5
    if new_stock <= threshold:
        try:
            from core.notifications import notify_low_stock
            notify_low_stock(product)
        except Exception as e:
            logger.warning("Low-stock notification failed: %s", e)


def increase_stock(product, quantity, order_number=None):
    """
    Increase product stock. Called when order is cancelled or returned.
    """
    with transaction.atomic():
        product.refresh_from_db()
        product.stock += quantity
        product.save(update_fields=["stock"])
    logger.info("Stock increased: product=%s qty=%s new_stock=%s order=%s",
                product.id, quantity, product.stock, order_number or "")


def release_stock_for_order(order):
    """
    Release (increase) stock for all OrderProducts in a cancelled order
    that had inventory reserved. Call when order status becomes Cancelled.
    """
    from orders.models import OrderProduct

    with transaction.atomic():
        for op in OrderProduct.objects.filter(order=order, inventory_reserved=True).select_related("product"):
            increase_stock(op.product, op.quantity, order.order_number)
            op.inventory_reserved = False
            op.save(update_fields=["inventory_reserved"])


def reserve_stock_for_order_product(order_product):
    """
    Reserve (decrease) stock for a single OrderProduct.
    Sets inventory_reserved=True. Call when order is finalized.
    """
    decrease_stock(order_product.product, order_product.quantity, order_product.order.order_number)
    order_product.inventory_reserved = True
    order_product.save(update_fields=["inventory_reserved"])


def get_low_stock_products(threshold=None):
    """
    Return products with stock at or below threshold.
    Uses Product.low_stock_threshold if threshold not passed.
    """
    from store.models import Product

    qs = Product.objects.filter(is_available=True)
    if threshold is not None:
        return qs.filter(stock__lte=threshold)
    # Use per-product threshold; default 5 if not set
    from django.db.models import F
    from django.db.models.functions import Coalesce
    return qs.annotate(
        thresh=Coalesce(F("low_stock_threshold"), 5)
    ).filter(stock__lte=F("thresh"))
