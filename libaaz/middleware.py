"""
Middleware for performance: cache headers on static and media so browsers load images/assets faster.
"""


class CacheHeadersMiddleware:
    """Set Cache-Control on /static/ and /media/ responses so browsers cache images and assets."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        path = request.path
        if path.startswith("/static/") or path.startswith("/media/"):
            # 1 day for static, 1 day for media (product/category images)
            response.setdefault("Cache-Control", "public, max-age=86400")
        return response
