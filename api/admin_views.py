"""
=============================================================================
ADMIN API FOR DESKTOP ADMIN APP (api/admin_views.py)
=============================================================================

CONCEPT: These endpoints are for a staff-only "admin" client (e.g. desktop
admin app). They expose dashboard stats, product list, orders, categories,
and users. Every view first checks that the request user is a staff user
(via _is_staff), then returns data accordingly.

WHY SEPARATE FROM MAIN VIEWS:
- Different permission model (IsAuthenticated + is_dashboard_admin).
- Different use case (back-office vs storefront). Keeping them in admin_views
  makes it clear which URLs are for admins and avoids mixing permission logic.
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from api.v1.permissions import IsDashboardAdmin

from django.db.models import Q, Sum
from django.utils import timezone
from datetime import timedelta

from store.models import Product
from category.models import Category
from orders.models import Order
from accounts.models import Account
from store.serializers import ProductSerializer, CategorySerializer
from api.serializers import OrderSerializer


# ---------------------------------------------------------------------------
# DASHBOARD STATS (GET) – counts and revenue for today and all time
# ---------------------------------------------------------------------------
@api_view(['GET'])
@permission_classes([IsDashboardAdmin])
def admin_dashboard_stats(request):
    today = timezone.now().date()
    orders_today = Order.objects.filter(is_ordered=True, created_at__date=today).count()
    total_orders = Order.objects.filter(is_ordered=True).count()
    total_revenue = Order.objects.filter(is_ordered=True).aggregate(s=Sum('order_total'))['s'] or 0
    total_products = Product.objects.filter(is_available=True).count()
    total_users = Account.objects.filter(role='customer').count()
    return Response({
        'orders_today': orders_today,
        'total_orders': total_orders,
        'total_revenue': float(total_revenue),
        'total_products': total_products,
        'total_users': total_users,
    })


# ---------------------------------------------------------------------------
# ADMIN PRODUCTS (GET) – paginated product list with optional search
# ---------------------------------------------------------------------------
# Unlike product_views.product_list, this shows ALL products (including
# is_available=False) so staff can manage inventory. Search on name/description.
@api_view(['GET'])
@permission_classes([IsDashboardAdmin])
def admin_products(request):
    search = request.GET.get('search', '')
    qs = Product.objects.all().select_related('category').order_by('-created_date')
    if search:
        qs = qs.filter(
            Q(product_name__icontains=search) | Q(description__icontains=search)
        )
    page_size = int(request.GET.get('page_size', 15))
    from django.core.paginator import Paginator
    paginator = Paginator(qs, page_size)
    page = paginator.get_page(request.GET.get('page', 1))
    serializer = ProductSerializer(page.object_list, many=True, context={'request': request})
    return Response({
        'count': paginator.count,
        'total_pages': paginator.num_pages,
        'current_page': page.number,
        'results': serializer.data,
    })


# ---------------------------------------------------------------------------
# ADMIN ORDERS (GET) – paginated orders with optional status filter
# ---------------------------------------------------------------------------
@api_view(['GET'])
@permission_classes([IsDashboardAdmin])
def admin_orders(request):
    status_filter = request.GET.get('status', '')
    qs = Order.objects.filter(is_ordered=True).order_by('-created_at')
    if status_filter:
        qs = qs.filter(status=status_filter)
    page_size = int(request.GET.get('page_size', 15))
    from django.core.paginator import Paginator
    paginator = Paginator(qs, page_size)
    page = paginator.get_page(request.GET.get('page', 1))
    serializer = OrderSerializer(page.object_list, many=True)
    return Response({
        'count': paginator.count,
        'total_pages': paginator.num_pages,
        'current_page': page.number,
        'results': serializer.data,
    })


# ---------------------------------------------------------------------------
# ADMIN CATEGORIES (GET) – full category list for dropdowns/management
# ---------------------------------------------------------------------------
@api_view(['GET'])
@permission_classes([IsDashboardAdmin])
def admin_categories(request):
    cats = Category.objects.all().order_by('category_name')
    serializer = CategorySerializer(cats, many=True, context={'request': request})
    return Response(serializer.data)


# ---------------------------------------------------------------------------
# ADMIN USERS (GET) – paginated user list with optional role filter
# ---------------------------------------------------------------------------
# We return a simple dict per user (id, email, name, role, is_active, date_joined)
# instead of AccountSerializer so we don't expose profile or extra fields.
@api_view(['GET'])
@permission_classes([IsDashboardAdmin])
def admin_users(request):
    role = request.GET.get('role', '')
    qs = Account.objects.all().order_by('-date_joined')
    if role:
        qs = qs.filter(role=role)
    page_size = int(request.GET.get('page_size', 15))
    from django.core.paginator import Paginator
    paginator = Paginator(qs, page_size)
    page = paginator.get_page(request.GET.get('page', 1))
    data = [{
        'id': u.id,
        'email': u.email,
        'first_name': u.first_name,
        'last_name': u.last_name,
        'role': getattr(u, 'role', 'customer'),
        'is_active': u.is_active,
        'date_joined': u.date_joined.isoformat() if u.date_joined else None,
    } for u in page.object_list]
    return Response({
        'count': paginator.count,
        'total_pages': paginator.num_pages,
        'current_page': page.number,
        'results': data,
    })


# ---------------------------------------------------------------------------
# ADMIN LOW STOCK (GET) – products at or below low-stock threshold
# ---------------------------------------------------------------------------
@api_view(['GET'])
@permission_classes([IsDashboardAdmin])
def admin_low_stock(request):
    """Products with stock <= low_stock_threshold (default 5)."""
    from store.services.inventory import get_low_stock_products
    from store.serializers import ProductSerializer

    threshold = request.GET.get('threshold')
    if threshold is not None:
        try:
            threshold = int(threshold)
        except (TypeError, ValueError):
            threshold = None

    products = get_low_stock_products(threshold=threshold)
    serializer = ProductSerializer(products, many=True, context={'request': request})
    return Response({
        'count': products.count(),
        'results': serializer.data,
    })
