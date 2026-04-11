"""
=============================================================================
API SERIALIZERS (api/serializers.py)
=============================================================================

CONCEPT: Serialization
----------------------
Serialization = converting Python objects (e.g. Django model instances) into
a format that can be sent over the network (usually JSON). Deserialization
is the reverse: turning incoming JSON into validated Python data (and optionally
into model instances).

WHY WE USE SERIALIZERS:
- Control exactly which fields are exposed in the API (security, consistency).
- Validate input (types, lengths, required fields) before touching the DB.
- Add computed/related fields (e.g. product_image URL, sub_total) that don't
  exist on the model.
- One place to define "what the API returns" so all views use the same shape.

TWO TYPES USED HERE:
1. ModelSerializer: tied to a Django model; auto-generates fields from the model.
2. Serializer (plain): for input-only payloads (e.g. OrderCreateSerializer)
   when we don't need to read back a single model instance.
"""

from rest_framework import serializers
from accounts.models import Account, UserProfile
from store.models import Product
from carts.models import CartItem
from orders.models import Order, OrderProduct


# ---------------------------------------------------------------------------
# USER PROFILE SERIALIZER
# ---------------------------------------------------------------------------
# Nested under Account. Exposes address and profile picture so the API
# can return user + profile in one response (e.g. for "my account" screen).
class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['address_line_1', 'address_line_2', 'city', 'state', 'country', 'profile_picture']


# ---------------------------------------------------------------------------
# ACCOUNT SERIALIZER
# ---------------------------------------------------------------------------
# source='userprofile': Django creates a related name from the model name
# (UserProfile -> userprofile). This embeds the profile in the account JSON.
# read_only: profile is not accepted on input here; we only output it.
class AccountSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(source='userprofile', read_only=True)

    class Meta:
        model = Account
        fields = ['id', 'email', 'first_name', 'last_name', 'username', 'phone_number', 'role', 'date_joined', 'profile']
        read_only_fields = ['id', 'date_joined']


# ---------------------------------------------------------------------------
# CART ITEM SERIALIZER
# ---------------------------------------------------------------------------
# Used when returning cart items. We add extra read-only fields so the
# client gets product name, price, image URL, and line total without
# extra requests.
# - SerializerMethodField: value comes from a method (get_<field_name>).
#   Lets us build absolute image URLs using request from context.
class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.product_name', read_only=True)
    product_price = serializers.IntegerField(source='product.price', read_only=True)
    product_image = serializers.SerializerMethodField()
    sub_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'product_name', 'product_price', 'product_image', 'sub_total']

    # Build full URL for product image so mobile/desktop can display it
    # without knowing the server host. context['request'] is set by the view.
    def get_product_image(self, obj):
        img = getattr(obj.product, 'images', None)
        if img:
            try:
                request = self.context.get('request')
                if request:
                    return request.build_absolute_uri(img.url)
                return img.url
            except (ValueError, AttributeError):
                pass
        return None

    # Delegate to model method so cart total logic stays in one place.
    def get_sub_total(self, obj):
        return obj.sub_total()


# ---------------------------------------------------------------------------
# ORDER PRODUCT SERIALIZER (line item inside an order)
# ---------------------------------------------------------------------------
# Nested inside OrderSerializer. Each Order has multiple OrderProducts;
# we list them as order_items with product name, quantity, price, variations.
class OrderProductSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.product_name', read_only=True)

    class Meta:
        model = OrderProduct
        fields = ['id', 'product', 'product_name', 'quantity', 'product_price', 'variations']


# ---------------------------------------------------------------------------
# ORDER SERIALIZER (full order with line items)
# ---------------------------------------------------------------------------
# orderproduct_set: Django's default related name for OrderProduct when
# it has a ForeignKey to Order. We rename it to order_items in the output
# for a clearer API. many=True because one order has many line items.
class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderProductSerializer(many=True, read_only=True, source='orderproduct_set')
    payment_method = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'first_name', 'last_name', 'phone', 'email',
            'address_line_1', 'address_line_2', 'country', 'state', 'city',
            'order_total', 'tax', 'discount_amount', 'coupon_code',
            'status', 'is_ordered', 'tracking_number', 'created_at',
            'payment_method', 'order_items'
        ]
        read_only_fields = ['order_number', 'created_at']

    def get_payment_method(self, obj):
        if obj.payment:
            return obj.payment.payment_method
        return 'COD'


# ---------------------------------------------------------------------------
# ORDER CREATE SERIALIZER (input for checkout)
# ---------------------------------------------------------------------------
# CONCEPT: This is a plain Serializer (not ModelSerializer) because we're
# only validating INPUT for creating an order. The view then uses
# validated_data to create Order, Payment, OrderProduct, etc.
# WHY: One schema for checkout payload (payment method, address, coupon)
# with validation (email format, max lengths) and optional fields (address_lat/lng,
# order_note, coupon_code) with safe defaults.
class OrderCreateSerializer(serializers.Serializer):
    """Input for creating an order (checkout)."""
    payment_method = serializers.CharField(max_length=100)
    first_name = serializers.CharField(max_length=50)
    last_name = serializers.CharField(max_length=50)
    phone = serializers.CharField(max_length=15)
    email = serializers.EmailField(max_length=50)
    address_line_1 = serializers.CharField(max_length=255)
    address_line_2 = serializers.CharField(max_length=255, required=False, allow_blank=True, default='')
    city = serializers.CharField(max_length=50)
    state = serializers.CharField(max_length=50, required=False, allow_blank=True, default='')
    country = serializers.CharField(max_length=50, required=False, allow_blank=True, default='')
    order_note = serializers.CharField(max_length=100, required=False, allow_blank=True, default='')
    coupon_code = serializers.CharField(max_length=50, required=False, allow_blank=True, default='')
    address_lat = serializers.DecimalField(max_digits=9, decimal_places=6, required=False, allow_null=True)
    address_lng = serializers.DecimalField(max_digits=9, decimal_places=6, required=False, allow_null=True)
