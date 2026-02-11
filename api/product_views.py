from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
from django.core.paginator import Paginator

from store.models import Product
from store.serializers import ProductSerializer


@api_view(['GET'])
@permission_classes([AllowAny])
def product_list(request):
    """List all products with pagination, search, and filtering"""
    products = Product.objects.filter(is_available=True)
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(product_name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Category filter
    category_slug = request.GET.get('category', '')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Price range
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    # Ordering
    ordering = request.GET.get('ordering', '-created_date')
    products = products.order_by(ordering)
    
    # Pagination
    page_size = int(request.GET.get('page_size', 12))
    paginator = Paginator(products, page_size)
    page = request.GET.get('page', 1)
    
    try:
        paged_products = paginator.page(page)
    except:
        paged_products = paginator.page(1)
    
    serializer = ProductSerializer(paged_products, many=True)
    
    return Response({
        'count': paginator.count,
        'total_pages': paginator.num_pages,
        'current_page': int(page),
        'results': serializer.data
    })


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


@api_view(['GET'])
@permission_classes([AllowAny])
def featured_products(request):
    """Get featured products (newest)"""
    products = Product.objects.filter(is_available=True).order_by('-created_date')[:8]
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)
