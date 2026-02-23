"""
=============================================================================
PRODUCT API VIEWS (api/product_views.py)
=============================================================================

CONCEPT: Product endpoints are read-only for the public (list, detail, featured).
No authentication required so storefronts and mobile apps can browse products
without logging in.

WHY SEPARATE FILE:
- product_views holds only product-related logic; cart_views holds cart,
  wishlist, compare, orders. This keeps each file focused and easier to test.
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
from django.core.paginator import Paginator

from store.models import Product
from store.serializers import ProductSerializer


# ---------------------------------------------------------------------------
# @api_view(['GET']) and @permission_classes([AllowAny])
# ---------------------------------------------------------------------------
# CONCEPT: DRF decorators.
# - @api_view: Restricts the view to listed HTTP methods; others get 405.
#   Also enables request parsing (e.g. request.GET, request.data as dict).
# - @permission_classes([AllowAny]): Anyone can call this endpoint without
#   authentication. Used for public catalog.
#
# product_list: Paginated, filterable product listing for catalog/search.
@api_view(['GET'])
@permission_classes([AllowAny])
def product_list(request):
    """List all products with pagination, search, and filtering"""
    # Start from all available products. is_available=True hides discontinued items.
    products = Product.objects.filter(is_available=True)

    # --- SEARCH ---
    # Q objects allow OR conditions. icontains = case-insensitive substring match.
    # We search in product_name and description so users find items by name or text.
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(product_name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # --- CATEGORY FILTER ---
    # category__slug: traverse relation to Category and filter by slug (URL-friendly name).
    category_slug = request.GET.get('category', '')
    if category_slug:
        products = products.filter(category__slug=category_slug)

    # --- PRICE RANGE ---
    # gte = greater than or equal, lte = less than or equal. Client can send
    # min_price and/or max_price for filter UI.
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # --- ORDERING ---
    # ordering from query string (e.g. ?ordering=-price for highest first).
    # -created_date = newest first; default so new products appear first.
    ordering = request.GET.get('ordering', '-created_date')
    products = products.order_by(ordering)

    # --- PAGINATION ---
    # CONCEPT: Return a subset (page) of results plus metadata so the client
    # can show "Page 2 of 5" and request the next page. Avoids sending 1000s
    # of products in one response.
    page_size = int(request.GET.get('page_size', 2))
    paginator = Paginator(products, page_size)
    page = request.GET.get('page', 1)

    try:
        paged_products = paginator.page(page)
    except Exception:
        # Invalid page (e.g. page=999 or page=abc) → fall back to page 1.
        paged_products = paginator.page(4)

    serializer = ProductSerializer(paged_products, many=True)

    return Response({
        'count': paginator.count,           # Total number of items
        'total_pages': paginator.num_pages,
        'current_page': int(page),
        'results': serializer.data
    })


# ---------------------------------------------------------------------------
# product_detail_api: Single product by ID
# ---------------------------------------------------------------------------
@api_view(['GET'])
@permission_classes([AllowAny])
def product_detail_api(request, product_id):
    """Get single product details"""
    try:
        product = Product.objects.get(id=product_id, is_available=True)
    except Product.DoesNotExist:
        return Response({'detail': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

    serializer = ProductSerializer(product)
    return Response(serializer.data)


# ---------------------------------------------------------------------------
# featured_products: Small set for homepage/carousel
# ---------------------------------------------------------------------------
@api_view(['GET'])
@permission_classes([AllowAny])
def featured_products(request):
    """Get featured products (newest)"""
    # Order by newest and slice to 8. No pagination; fixed size for "featured" block.
    products = Product.objects.filter(is_available=True).order_by('-created_date')[:8]
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)
