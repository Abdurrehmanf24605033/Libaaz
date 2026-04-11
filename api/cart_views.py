"""
=============================================================================
CART, CATEGORIES, WISHLIST, COMPARE, ORDERS API (api/cart_views.py)
=============================================================================

CONCEPT: This module handles everything related to "shopping session": cart,
categories (for nav/filters), wishlist, compare list, and order creation/listing.
Desktop app can work anonymously using X-Cart-Id header, or as logged-in user.

WHY ONE MODULE:
- Cart, wishlist, and compare share the same "identity" logic (cart_id / user).
- Order creation reads from the cart, so keeping them together avoids circular
  imports and keeps checkout flow in one place.
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.db import transaction
from django.conf import settings

from store.models import Product, Variation
from category.models import Category
from store.serializers import ProductSerializer, CategorySerializer
from carts.models import Cart, CartItem
from store.models import Wishlist, Compare
from orders.models import Order, OrderProduct, Payment
from api.serializers import CartItemSerializer, OrderSerializer, OrderCreateSerializer
from core.models import Coupon


# =============================================================================
# CART IDENTITY HELPERS
# =============================================================================
# CONCEPT: We need a stable identifier for "this user's cart" that works for:
# 1) Logged-in users → use user id (e.g. "user_5")
# 2) Web (session) → use Django session key
# 3) Desktop app (no browser session) → client sends X-Cart-Id header (e.g. UUID)
#    and reuses it so the same cart is used across requests.
#
# WHY: Anonymous desktop users don't have a session; without a header they
# couldn't have a persistent cart. With X-Cart-Id, the app generates an ID
# once and sends it with every request.

def _get_cart_id(request):
    """Cart id: from header X-Cart-Id (desktop) or session (web)."""
    cart_id = request.headers.get('X-Cart-Id', '').strip()
    if cart_id:
        return cart_id
    if request.user.is_authenticated:
        return f"user_{request.user.id}"
    session = getattr(request, 'session', None)
    if session and session.session_key:
        return session.session_key
    return None


def _get_or_create_cart(request):
    """Get existing cart for this identity or create one. Returns None if no cart_id (e.g. no header, no session)."""
    cart_id = _get_cart_id(request)
    if not cart_id:
        return None
    cart, _ = Cart.objects.get_or_create(cart_id=cart_id, defaults={})
    return cart


def _get_cart_items(request):
    """Cart items for current request: by user if logged in, else by cart (session or X-Cart-Id)."""
    if request.user.is_authenticated:
        return CartItem.objects.filter(user=request.user, is_active=True).select_related('product', 'product__category')
    cart = _get_or_create_cart(request)
    if not cart:
        return CartItem.objects.none()
    return CartItem.objects.filter(cart=cart, is_active=True).select_related('product', 'product__category')


# =============================================================================
# CATEGORIES (public list for nav/filters)
# =============================================================================
@api_view(['GET'])
@permission_classes([AllowAny])
def category_list(request):
    categories = Category.objects.all().order_by('category_name')
    serializer = CategorySerializer(categories, many=True, context={'request': request})
    return Response(serializer.data)


# =============================================================================
# CART LIST (GET) – current cart contents
# =============================================================================
@api_view(['GET'])
@permission_classes([AllowAny])
def cart_list(request):
    items = _get_cart_items(request)
    serializer = CartItemSerializer(items, many=True, context={'request': request})
    total = sum(item.sub_total() for item in items)
    return Response({'items': serializer.data, 'total': total, 'count': sum(i.quantity for i in items)})


# =============================================================================
# CART ADD (POST) – add product to cart
# =============================================================================
# Logic: validate product and stock → find or create cart → find existing
# cart item for same product (and optionally same variations) or create new one.
# Cap quantity per line at 10.
@api_view(['POST'])
@permission_classes([AllowAny])
def cart_add(request):
    product_id = request.data.get('product_id')
    quantity = int(request.data.get('quantity', 1))
    if not product_id:
        return Response({'detail': 'product_id required'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        product = Product.objects.get(id=product_id, is_available=True)
    except Product.DoesNotExist:
        return Response({'detail': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
    if product.stock < quantity:
        return Response({'detail': 'Not enough stock'}, status=status.HTTP_400_BAD_REQUEST)
    cart = _get_or_create_cart(request)
    if not cart and not request.user.is_authenticated:
        return Response({'detail': 'Send X-Cart-Id header or log in'}, status=status.HTTP_400_BAD_REQUEST)
    variation_ids = request.data.get('variation_ids', [])
    variations = list(Variation.objects.filter(id__in=variation_ids, product=product)) if variation_ids else []

    if request.user.is_authenticated:
        existing = CartItem.objects.filter(product=product, user=request.user).first()
    else:
        existing = CartItem.objects.filter(product=product, cart=cart).first() if cart else None

    if existing:
        existing.quantity = min(existing.quantity + quantity, 10)
        existing.save()
        item = existing
    else:
        item = CartItem(
            product=product,
            quantity=quantity,
            user=request.user if request.user.is_authenticated else None,
            cart=cart,
        )
        item.save()
        if variations:
            item.variations.set(variations)
    serializer = CartItemSerializer(item, context={'request': request})
    return Response(serializer.data, status=status.HTTP_201_CREATED)


# =============================================================================
# CART ITEM DETAIL (PATCH = update qty, DELETE = remove)
# =============================================================================
# We only allow changing quantity (1–10) or deleting. Item must belong to
# current cart (via _get_cart_items) so users can't modify others' items.
@api_view(['PATCH', 'DELETE'])
@permission_classes([AllowAny])
def cart_item_detail(request, item_id):
    items = _get_cart_items(request)
    item = items.filter(id=item_id).first()
    if not item:
        return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    if request.method == 'PATCH':
        qty = request.data.get('quantity')
        if qty is not None:
            qty = max(1, min(10, int(qty)))
            item.quantity = qty
            item.save()
        serializer = CartItemSerializer(item, context={'request': request})
        return Response(serializer.data)
    item.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# =============================================================================
# WISHLIST – same identity idea as cart (user or session/X-Cart-Id)
# =============================================================================
def _wishlist_queryset(request):
    if request.user.is_authenticated:
        return Wishlist.objects.filter(user=request.user)
    sk = _get_cart_id(request)
    if not sk:
        return Wishlist.objects.none()
    return Wishlist.objects.filter(session_key=sk)


@api_view(['GET'])
@permission_classes([AllowAny])
def wishlist_list(request):
    items = _wishlist_queryset(request).select_related('product', 'product__category')
    serializer = ProductSerializer([i.product for i in items], many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['POST', 'DELETE'])
@permission_classes([AllowAny])
def wishlist_toggle(request, product_id):
    try:
        product = Product.objects.get(id=product_id, is_available=True)
    except Product.DoesNotExist:
        return Response({'detail': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
    user = request.user if request.user.is_authenticated else None
    session_key = _get_cart_id(request) if not user else ''
    if request.method == 'POST':
        if user:
            Wishlist.objects.get_or_create(user=user, product=product, defaults={'session_key': ''})
        elif session_key:
            Wishlist.objects.get_or_create(session_key=session_key, product=product, defaults={'user': None})
        else:
            return Response({'detail': 'Cannot add: provide X-Cart-Id header'}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'detail': 'Added'}, status=status.HTTP_201_CREATED)
    if user:
        Wishlist.objects.filter(user=user, product=product).delete()
    elif session_key:
        Wishlist.objects.filter(session_key=session_key, product=product).delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# =============================================================================
# COMPARE – list of products to compare (same identity pattern)
# =============================================================================
def _compare_queryset(request):
    if request.user.is_authenticated:
        return Compare.objects.filter(user=request.user)
    sk = _get_cart_id(request)
    if not sk:
        return Compare.objects.none()
    return Compare.objects.filter(session_key=sk)


@api_view(['GET'])
@permission_classes([AllowAny])
def compare_list(request):
    ids = list(_compare_queryset(request).values_list('product_id', flat=True))
    products = Product.objects.filter(id__in=ids, is_available=True).order_by('id')
    order = {pid: i for i, pid in enumerate(ids)}
    products = sorted(products, key=lambda p: order.get(p.id, 999))
    serializer = ProductSerializer(products, many=True, context={'request': request})
    return Response({'products': serializer.data})


@api_view(['POST', 'DELETE'])
@permission_classes([AllowAny])
def compare_toggle(request, product_id):
    try:
        product = Product.objects.get(id=product_id, is_available=True)
    except Product.DoesNotExist:
        return Response({'detail': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
    user = request.user if request.user.is_authenticated else None
    session_key = _get_cart_id(request) if not user else ''
    if request.method == 'POST':
        if user:
            Compare.objects.get_or_create(user=user, product=product, defaults={'session_key': ''})
        elif session_key:
            Compare.objects.get_or_create(session_key=session_key, product=product, defaults={'user': None})
        else:
            return Response({'detail': 'Cannot add: provide X-Cart-Id header'}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'detail': 'Added'}, status=status.HTTP_201_CREATED)
    if user:
        Compare.objects.filter(user=user, product=product).delete()
    elif session_key:
        Compare.objects.filter(session_key=session_key, product=product).delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# =============================================================================
# ORDER CREATE (POST) – checkout: create Order + Payment + OrderProducts, clear cart
# =============================================================================
# CONCEPT: Atomic transaction. Either everything is created and cart cleared,
# or nothing changes (e.g. if DB fails mid-way). Prevents "order created but
# cart not cleared" or "payment row without order".
#
# Flow: Validate cart not empty → validate checkout payload (OrderCreateSerializer)
# → compute subtotal, tax, optional coupon discount → create Payment then Order
# then OrderProducts → delete cart items.
@api_view(['POST'])
@permission_classes([AllowAny])
def order_create(request):
    items = _get_cart_items(request)
    if not items:
        return Response({'detail': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
    ser = OrderCreateSerializer(data=request.data)
    if not ser.is_valid():
        return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
    data = ser.validated_data
    user = request.user if request.user.is_authenticated else None
    # Tax 2% placeholder
    subtotal = sum(it.sub_total() for it in items)
    tax_rate = getattr(settings, 'TAX_RATE', 0.02)
    tax = round(subtotal * tax_rate, 2)
    discount = 0
    if data.get('coupon_code'):
        try:
            coupon = Coupon.objects.get(code=data['coupon_code'].strip(), is_active=True)
            discount = min(coupon.discount_amount or 0, subtotal)
        except Coupon.DoesNotExist:
            pass
    order_total = round(subtotal + tax - discount, 2)
    next_num = Order.objects.count() + 1
    order_number = (f"{user.id}" if user else "g") + str(next_num).zfill(9)
    payment_id = f"pay_{order_number}"
    with transaction.atomic():
        payment = Payment.objects.create(
            user=user,
            payment_id=payment_id,
            payment_method=data['payment_method'],
            amount_paid=str(order_total),
            status='Pending',
        )
        order = Order.objects.create(
            user=user,
            payment=payment,
            order_number=order_number,
            first_name=data['first_name'],
            last_name=data['last_name'],
            phone=data['phone'],
            email=data['email'],
            address_line_1=data['address_line_1'],
            address_line_2=data.get('address_line_2', ''),
            city=data['city'],
            state=data['state'],
            country=data['country'],
            order_note=data.get('order_note', ''),
            order_total=order_total,
            tax=tax,
            coupon_code=data.get('coupon_code', ''),
            discount_amount=discount,
            status='New',
            ip=request.META.get('REMOTE_ADDR', '')[:20],
            is_ordered=True,
            address_lat=data.get('address_lat'),
            address_lng=data.get('address_lng'),
        )
        for it in items:
            op = OrderProduct.objects.create(
                order=order,
                payment=payment,
                user=user,
                product=it.product,
                quantity=it.quantity,
                product_price=float(it.product.price),
                ordered=True,
            )
            op.variations.set(it.variations.all())
        items.delete()
    serializer = OrderSerializer(order)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


# =============================================================================
# ORDER LIST & DETAIL
# Authenticated users see their own orders.
# Guests can pass ?email=... to look up orders placed with that email.
# =============================================================================
@api_view(['GET'])
@permission_classes([AllowAny])
def order_list(request):
    if request.user.is_authenticated:
        orders = Order.objects.filter(user=request.user, is_ordered=True).order_by('-created_at')
    else:
        email = request.query_params.get('email', '').strip()
        if not email:
            return Response([], status=status.HTTP_200_OK)
        orders = Order.objects.filter(email=email, is_ordered=True).order_by('-created_at')
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def order_detail(request, order_id):
    if request.user.is_authenticated:
        order = Order.objects.filter(id=order_id, user=request.user, is_ordered=True).first()
    else:
        email = request.query_params.get('email', '').strip()
        if email:
            order = Order.objects.filter(id=order_id, email=email, is_ordered=True).first()
        else:
            order = Order.objects.filter(id=order_id, is_ordered=True).first()
    if not order:
        return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    serializer = OrderSerializer(order)
    return Response(serializer.data)
