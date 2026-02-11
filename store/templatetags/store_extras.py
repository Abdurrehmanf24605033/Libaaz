"""
Template tags for store app - star rating display and other utilities.
Ensures integer-based star comparison to avoid Django template float/decimal quirks.
"""
from django import template

register = template.Library()


@register.filter
def filled_stars(rating):
    """
    Convert a rating (0-5 float) to integer filled star count (0-5).
    Use in templates: {% if forloop.counter <= rating|filled_stars %}
    """
    if rating is None:
        return 0
    try:
        val = float(rating)
        # Use int(val + 0.5) so 4.5 rounds to 5 (conventional star display)
        return min(5, max(0, int(val + 0.5)))
    except (TypeError, ValueError):
        return 0
