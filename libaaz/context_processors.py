def sellify_search(request):
    """Provide search keyword for sellify header, safely handling missing GET params."""
    keyword = request.GET.get("keyword", "") or request.GET.get("q", "")
    return {"sellify_search_value": keyword}
