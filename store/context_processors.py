from .models import Compare, Wishlist


def wishlist_counter(request):
    """
    Show wishlist item count in navbar.
    Only for authenticated users.
    """
    count = 0
    if getattr(request, "user", None) is not None and request.user.is_authenticated:
        try:
            count = Wishlist.objects.filter(user=request.user).count()
        except Exception:
            count = 0
    return {"wishlist_count": count}


def compare_counter(request):
    """
    Compare count for navbar.
    - Auth users: persistent Compare table
    - Guests: session compare_ids
    """
    if getattr(request, "user", None) is not None and request.user.is_authenticated:
        try:
            return {"compare_count": Compare.objects.filter(user=request.user).count()}
        except Exception:
            return {"compare_count": 0}

    ids = request.session.get("compare_ids", [])
    if not isinstance(ids, list):
        ids = []
    return {"compare_count": len(ids)}

