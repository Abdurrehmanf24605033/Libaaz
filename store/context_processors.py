from .models import Compare, Wishlist


def wishlist_counter(request):
    """
    Show wishlist item count in navbar.
    Auth users: DB count. Guests on /app/: session_key count.
    """
    count = 0
    try:
        if getattr(request, "user", None) and request.user.is_authenticated:
            count = Wishlist.objects.filter(user=request.user).count()
        elif request.path.startswith("/app/"):
            sk = getattr(request.session, "session_key", None)
            if not sk and hasattr(request, "session") and request.session:
                request.session.create()
                sk = request.session.session_key
            if sk:
                count = Wishlist.objects.filter(session_key=sk).count()
    except Exception:
        count = 0
    return {"wishlist_count": count}


def compare_counter(request):
    """
    Compare count for navbar.
    - Auth users: Compare table
    - Guests on /app/: Compare table via session_key
    - Guests on main site: session compare_ids (legacy)
    """
    try:
        if getattr(request, "user", None) and request.user.is_authenticated:
            return {"compare_count": Compare.objects.filter(user=request.user).count()}
        if request.path.startswith("/app/"):
            sk = getattr(request.session, "session_key", None)
            if not sk and hasattr(request, "session") and request.session:
                request.session.create()
                sk = request.session.session_key
            if sk:
                return {"compare_count": Compare.objects.filter(session_key=sk).count()}
        ids = request.session.get("compare_ids", [])
        if not isinstance(ids, list):
            ids = []
        return {"compare_count": len(ids)}
    except Exception:
        return {"compare_count": 0}

