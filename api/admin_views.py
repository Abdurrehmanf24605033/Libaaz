"""Admin API for desktop admin app. Requires staff user."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.db.models import Q, Sum
from django.utils import timezone
from datetime import timedelta

from store.models import Product
from category.models import Category
from orders.models import Order
from accounts.models import Account
from store.serializers import ProductSerializer, CategorySerializer
from api.serializers import OrderSerializer


def _is_staff(request):
    return request.user.is_authenticated and getattr(request.user, 'is_dashboard_admin', False)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_dashboard_stats(request):
    if not _is_staff(request):
        return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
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


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_products(request):
    if not _is_staff(request):
        return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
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


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_orders(request):
    if not _is_staff(request):
        return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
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


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_categories(request):
    if not _is_staff(request):
        return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
    cats = Category.objects.all().order_by('category_name')
    serializer = CategorySerializer(cats, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_users(request):
    if not _is_staff(request):
        return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
    from accounts.models import Account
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
