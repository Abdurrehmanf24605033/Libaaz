from rest_framework import serializers
from accounts.models import Account, UserProfile
from store.models import Product
from carts.models import CartItem
from orders.models import Order, OrderProduct


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['address_line_1', 'address_line_2', 'city', 'state', 'country', 'profile_picture']


class AccountSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(source='userprofile', read_only=True)
    
    class Meta:
        model = Account
        fields = ['id', 'email', 'first_name', 'last_name', 'username', 'phone_number', 'role', 'date_joined', 'profile']
        read_only_fields = ['id', 'date_joined']


class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.product_name', read_only=True)
    product_price = serializers.IntegerField(source='product.price', read_only=True)
    product_image = serializers.ImageField(source='product.images', read_only=True)
    sub_total = serializers.SerializerMethodField()
    
    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'sub_total']

    def get_sub_total(self, obj):
        return obj.sub_total()


class OrderProductSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.product_name', read_only=True)
    
    class Meta:
        model = OrderProduct
        fields = ['id', 'product', 'product_name', 'quantity', 'product_price', 'variations']


class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderProductSerializer(many=True, read_only=True, source='orderproduct_set')
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'first_name', 'last_name', 'phone', 'email',
            'address_line_1', 'address_line_2', 'country', 'state', 'city',
            'order_total', 'tax', 'status', 'is_ordered', 'created_at', 'order_items'
        ]
        read_only_fields = ['order_number', 'created_at']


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
