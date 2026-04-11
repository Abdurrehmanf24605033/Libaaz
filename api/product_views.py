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
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator
from django.core.cache import cache
import hashlib

from store.models import Product, ReviewRating
from store.serializers import ProductSerializer, ReviewRatingSerializer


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
    # Cache identical read-only requests for 2 minutes to stop hammering from mobile polls
    cache_key = 'api_products_' + hashlib.md5(request.GET.urlencode().encode()).hexdigest()
    cached = cache.get(cache_key)
    if cached is not None:
        return Response(cached)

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

    response_data = {
        'count': paginator.count,
        'total_pages': paginator.num_pages,
        'current_page': int(page),
        'results': serializer.data
    }
    cache.set(cache_key, response_data, 120)  # cache for 2 minutes
    return Response(response_data)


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


@api_view(['GET'])
@permission_classes([AllowAny])
def showcase_sections(request):
    """
    Returns 4 curated product showcase lists for the home page:
    - hot_releases: newest 3 products
    - deals_outlet: highest-priced 3 products
    - top_selling: best-selling 3 products (by order quantity)
    - trendy: random 3 products
    Each list has an 'id', 'label', 'icon', 'accent' color, and 'products' array.
    """
    base_qs = Product.objects.filter(is_available=True).select_related('category')

    hot_releases = list(base_qs.order_by('-created_date')[:3])

    deals_outlet = list(base_qs.order_by('-price')[:3])

    try:
        top_selling = list(
            base_qs.annotate(
                total_sold=Coalesce(
                    Sum(
                        'orderproduct__quantity',
                        filter=Q(orderproduct__order__is_ordered=True),
                    ),
                    0,
                )
            ).order_by('-total_sold', '-created_date')[:3]
        )
    except Exception:
        top_selling = list(base_qs.order_by('-created_date')[:3])

    trendy = list(base_qs.order_by('?')[:3])

    sections = [
        {
            'id': 'hot',
            'label': 'Hot Releases',
            'icon': 'flame',
            'accent': '#01796F',
            'accentBg': '#e8f5f3',
            'products': ProductSerializer(hot_releases, many=True).data,
        },
        {
            'id': 'deals',
            'label': 'Deals & Outlet',
            'icon': 'pricetag',
            'accent': '#7c3aed',
            'accentBg': '#ede9fe',
            'products': ProductSerializer(deals_outlet, many=True).data,
        },
        {
            'id': 'top',
            'label': 'Top Selling',
            'icon': 'star',
            'accent': '#ea580c',
            'accentBg': '#fff7ed',
            'products': ProductSerializer(top_selling, many=True).data,
        },
        {
            'id': 'trendy',
            'label': 'Trendy',
            'icon': 'sparkles',
            'accent': '#db2777',
            'accentBg': '#fdf2f8',
            'products': ProductSerializer(trendy, many=True).data,
        },
    ]

    return Response(sections)


@api_view(['GET'])
@permission_classes([AllowAny])
def home_reviews(request):
    """Latest 6 approved customer reviews for the home page."""
    reviews = (
        ReviewRating.objects.filter(status=True)
        .select_related('user', 'product', 'product__category')
        .order_by('-created_at')[:6]
    )
    serializer = ReviewRatingSerializer(reviews, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def product_reviews(request, product_id):
    """All approved reviews for a single product."""
    reviews = (
        ReviewRating.objects.filter(product_id=product_id, status=True)
        .select_related('user')
        .order_by('-created_at')
    )
    serializer = ReviewRatingSerializer(reviews, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([AllowAny])
def submit_review(request, product_id):
    """
    Submit a review for a product.
    Requires: rating (float), reviewer_name (str), reviewer_email (str),
              subject (str, optional), review (str, optional).
    If the user is authenticated the user FK is set automatically.
    """
    try:
        product = Product.objects.get(id=product_id, is_available=True)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found.'}, status=404)

    data = request.data
    rating = data.get('rating')
    reviewer_name = data.get('reviewer_name', '').strip()
    reviewer_email = data.get('reviewer_email', '').strip()

    if not rating:
        return Response({'error': 'rating is required.'}, status=400)
    if not reviewer_email:
        return Response({'error': 'reviewer_email is required.'}, status=400)
    if not reviewer_name:
        return Response({'error': 'reviewer_name is required.'}, status=400)

    user = request.user if request.user.is_authenticated else None

    review_obj = ReviewRating.objects.create(
        product=product,
        user=user,
        reviewer_name=reviewer_name,
        reviewer_email=reviewer_email,
        subject=data.get('subject', ''),
        review=data.get('review', ''),
        rating=float(rating),
        ip=request.META.get('REMOTE_ADDR', ''),
        status=True,
    )
    return Response(ReviewRatingSerializer(review_obj).data, status=201)
