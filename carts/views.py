from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from store.models import Product, Variation
from .models import Cart, CartItem
from django.core.exceptions import ObjectDoesNotExist
from django.contrib.auth.decorators import login_required

# Create your views here.
from django.http import JsonResponse, HttpResponse


MAX_QTY_PER_ITEM = 10


def _cart_redirect(request, default="cart"):
    """Redirect to /app/cart/ when coming from Sellify app, else cart."""
    ref = request.META.get("HTTP_REFERER", "") or ""
    next_url = request.GET.get("next") or request.POST.get("next") or ""
    if next_url and next_url.startswith("/"):
        return next_url
    if "/app/" in ref:
        return "/app/cart/"
    return default


def _is_ajax(request) -> bool:
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def _cart_count_for_request(request) -> int:
    """
    Return current cart count (sum of quantities) for navbar updates.
    """
    cart_count = 0
    try:
        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user, is_active=True)
        else:
            cart = Cart.objects.filter(cart_id=_cart_id(request))
            cart_items = CartItem.objects.filter(cart=cart[:1], is_active=True)
        for item in cart_items:
            cart_count += item.quantity
    except Exception:
        cart_count = 0
    return cart_count

def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart

def add_cart(request, product_id):
    current_user = request.user
    product = get_object_or_404(Product, id=product_id)  # get the product

    # Stock / availability validation
    if not product.is_available or product.stock <= 0:
        if _is_ajax(request):
            return JsonResponse(
                {"ok": False, "message": "Product is out of stock.", "cart_count": _cart_count_for_request(request)},
                status=400,
            )
        return redirect(_cart_redirect(request))

    # If the user is authenticated
    if current_user.is_authenticated:
        product_variation = []
        if request.method == 'POST':
            for item in request.POST:
                key = item
                value = request.POST[key]

                try:
                    variation = Variation.objects.get(product=product, variation_category__iexact=key, variation_value__iexact=value)
                    product_variation.append(variation)
                except:
                    pass


        is_cart_item_exists = CartItem.objects.filter(product=product, user=current_user).exists()
        if is_cart_item_exists:
            cart_item = CartItem.objects.filter(product=product, user=current_user)
            ex_var_list = []
            id = []
            for item in cart_item:
                existing_variation = item.variations.all()
                ex_var_list.append(list(existing_variation))
                id.append(item.id)

            if product_variation in ex_var_list:
                # increase the cart item quantity
                index = ex_var_list.index(product_variation)
                item_id = id[index]
                item = CartItem.objects.get(product=product, id=item_id)
                if item.quantity + 1 > min(product.stock, MAX_QTY_PER_ITEM):
                    if _is_ajax(request):
                        return JsonResponse(
                            {
                                "ok": False,
                                "message": "Maximum quantity reached for this item.",
                                "cart_count": _cart_count_for_request(request),
                            },
                            status=400,
                        )
                    return redirect(_cart_redirect(request))
                item.quantity += 1
                item.save()

            else:
                item = CartItem.objects.create(product=product, quantity=1, user=current_user)
                if len(product_variation) > 0:
                    item.variations.clear()
                    item.variations.add(*product_variation)
                item.save()
        else:
            cart_item = CartItem.objects.create(
                product = product,
                quantity = 1,
                user = current_user,
            )
            if len(product_variation) > 0:
                cart_item.variations.clear()
                cart_item.variations.add(*product_variation)
            cart_item.save()
        if _is_ajax(request):
            return JsonResponse(
                {"ok": True, "message": "Added to cart.", "product_name": product.product_name, "cart_count": _cart_count_for_request(request)},
                status=200,
            )
        return redirect(_cart_redirect(request))
    # If the user is not authenticated
    else:
        product_variation = []
        if request.method == 'POST':
            for item in request.POST:
                key = item
                value = request.POST[key]

                try:
                    variation = Variation.objects.get(product=product, variation_category__iexact=key, variation_value__iexact=value)
                    product_variation.append(variation)
                except:
                    pass


        try:
            cart = Cart.objects.get(cart_id=_cart_id(request)) # get the cart using the cart_id present in the session
        except Cart.DoesNotExist:
            cart = Cart.objects.create(
                cart_id = _cart_id(request)
            )
        cart.save()

        is_cart_item_exists = CartItem.objects.filter(product=product, cart=cart).exists()
        if is_cart_item_exists:
            cart_item = CartItem.objects.filter(product=product, cart=cart)
            # existing_variations -> database
            # current variation -> product_variation
            # item_id -> database
            ex_var_list = []
            id = []
            for item in cart_item:
                existing_variation = item.variations.all()
                ex_var_list.append(list(existing_variation))
                id.append(item.id)

            print(ex_var_list)

            if product_variation in ex_var_list:
                # increase the cart item quantity
                index = ex_var_list.index(product_variation)
                item_id = id[index]
                item = CartItem.objects.get(product=product, id=item_id)
                if item.quantity + 1 > min(product.stock, MAX_QTY_PER_ITEM):
                    if _is_ajax(request):
                        return JsonResponse(
                            {
                                "ok": False,
                                "message": "Maximum quantity reached for this item.",
                                "cart_count": _cart_count_for_request(request),
                            },
                            status=400,
                        )
                    return redirect(_cart_redirect(request))
                item.quantity += 1
                item.save()

            else:
                item = CartItem.objects.create(product=product, quantity=1, cart=cart)
                if len(product_variation) > 0:
                    item.variations.clear()
                    item.variations.add(*product_variation)
                item.save()
        else:
            cart_item = CartItem.objects.create(
                product = product,
                quantity = 1,
                cart = cart,
            )
            if len(product_variation) > 0:
                cart_item.variations.clear()
                cart_item.variations.add(*product_variation)
            cart_item.save()
        if _is_ajax(request):
            return JsonResponse(
                {"ok": True, "message": "Added to cart.", "product_name": product.product_name, "cart_count": _cart_count_for_request(request)},
                status=200,
            )
        return redirect(_cart_redirect(request))


def decrease_cart_quantity(request, cart_item_id):
    """Decrease quantity for the given cart item (POST or GET). Item must belong to current user or session cart."""
    if request.user.is_authenticated:
        cart_item = CartItem.objects.filter(
            id=cart_item_id,
            user=request.user,
            is_active=True,
        ).select_related('product').first()
    else:
        try:
            cart = Cart.objects.get(cart_id=_cart_id(request))
        except Cart.DoesNotExist:
            return redirect(_cart_redirect(request))
        cart_item = CartItem.objects.filter(
            id=cart_item_id,
            cart=cart,
            is_active=True,
        ).select_related('product').first()
    if not cart_item:
        return redirect(_cart_redirect(request))
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()
    return redirect(_cart_redirect(request))


def remove_cart(request, product_id, cart_item_id):
    product = get_object_or_404(Product, id=product_id)
    if request.user.is_authenticated:
        cart_item = CartItem.objects.filter(
            id=cart_item_id,
            product=product,
            user=request.user,
            is_active=True,
        ).first()
    else:
        try:
            cart = Cart.objects.get(cart_id=_cart_id(request))
        except Cart.DoesNotExist:
            return redirect(_cart_redirect(request))
        cart_item = CartItem.objects.filter(
            id=cart_item_id,
            product=product,
            cart=cart,
            is_active=True,
        ).first()
    if not cart_item:
        return redirect(_cart_redirect(request))
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()
    return redirect(_cart_redirect(request))


def remove_cart_item(request, product_id, cart_item_id):
    product = get_object_or_404(Product, id=product_id)
    if request.user.is_authenticated:
        cart_item = CartItem.objects.get(product=product, user=request.user, id=cart_item_id)
    else:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_item = CartItem.objects.get(product=product, cart=cart, id=cart_item_id)
    cart_item.delete()
    return redirect(_cart_redirect(request))


def _get_cart_totals(request):
    """Return total, quantity, tax, grand_total, discount, applied_coupon from cart + session coupon."""
    total = 0
    quantity = 0
    discount = 0
    applied_coupon = None
    try:
        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user, is_active=True)
        else:
            cart = Cart.objects.get(cart_id=_cart_id(request))
            cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity
    except ObjectDoesNotExist:
        cart_items = []
    tax = (2 * total) / 100
    grand_total = total + tax
    code = request.session.get('applied_coupon_code')
    if code:
        from core.models import Coupon
        try:
            coupon = Coupon.objects.get(code__iexact=code.strip(), is_active=True)
            if coupon.is_valid():
                applied_coupon = coupon
                if coupon.discount_type == Coupon.TYPE_PERCENT:
                    discount = float(total * (coupon.value / 100))
                else:
                    discount = float(coupon.value)
                if coupon.min_purchase and total < float(coupon.min_purchase):
                    discount = 0
                    applied_coupon = None
                else:
                    discount = min(discount, total)
        except Coupon.DoesNotExist:
            pass
    grand_total = max(0, total + tax - discount)
    return total, quantity, tax, grand_total, discount, applied_coupon, cart_items


def apply_coupon(request):
    """Apply coupon code (POST code=). Stores in session and redirects to cart."""
    if request.method != 'POST':
        return redirect(_cart_redirect(request))
    code = (request.POST.get('code') or '').strip().upper()
    if not code:
        messages.warning(request, 'Please enter a coupon code.')
        return redirect(_cart_redirect(request))
    from core.models import Coupon
    try:
        coupon = Coupon.objects.get(code__iexact=code, is_active=True)
        if not coupon.is_valid():
            messages.error(request, 'This coupon has expired or reached its usage limit.')
            return redirect(_cart_redirect(request))
        total = 0
        if request.user.is_authenticated:
            for item in CartItem.objects.filter(user=request.user, is_active=True):
                total += item.product.price * item.quantity
        else:
            try:
                cart = Cart.objects.get(cart_id=_cart_id(request))
                for item in CartItem.objects.filter(cart=cart, is_active=True):
                    total += item.product.price * item.quantity
            except Cart.DoesNotExist:
                pass
        if coupon.min_purchase and total < float(coupon.min_purchase):
            messages.warning(request, f'Minimum purchase of Rs {coupon.min_purchase} required for this coupon.')
            return redirect(_cart_redirect(request))
        request.session['applied_coupon_code'] = coupon.code
        messages.success(request, f'Coupon "{coupon.code}" applied successfully.')
    except Coupon.DoesNotExist:
        request.session.pop('applied_coupon_code', None)
        messages.error(request, 'Invalid coupon code.')
    return redirect(_cart_redirect(request))


def remove_coupon(request):
    """Remove applied coupon from session."""
    request.session.pop('applied_coupon_code', None)
    messages.info(request, 'Coupon removed.')
    return redirect(_cart_redirect(request))


def cart(request, total=0, quantity=0, cart_items=None):
    total, quantity, tax, grand_total, discount, applied_coupon, cart_items = _get_cart_totals(request)
    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items or [],
        'tax': tax,
        'grand_total': grand_total,
        'discount': discount,
        'applied_coupon': applied_coupon,
    }
    return render(request, 'store/cart.html', context)


def checkout(request, total=0, quantity=0, cart_items=None):
    from orders.forms import OrderForm
    from accounts.models import UserProfile

    total, quantity, tax, grand_total, discount, applied_coupon, cart_items = _get_cart_totals(request)
    userprofile = None
    initial = {}
    if request.user.is_authenticated:
        try:
            userprofile = UserProfile.objects.get(user=request.user)
        except UserProfile.DoesNotExist:
            pass
        initial = {
            'first_name': request.user.first_name or '',
            'last_name': request.user.last_name or '',
            'email': request.user.email or '',
            'phone': getattr(request.user, 'phone_number', '') or '',
        }
        if userprofile:
            initial.update({
                'address_line_1': userprofile.address_line_1 or '',
                'address_line_2': userprofile.address_line_2 or '',
                'city': userprofile.city or '',
                'state': userprofile.state or '',
                'country': userprofile.country or '',
            })
    form = OrderForm(initial=initial)
    try:
        from django.conf import settings
        google_maps_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', '') or ''
    except Exception:
        google_maps_key = ''
    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items or [],
        'tax': tax,
        'grand_total': grand_total,
        'discount': discount,
        'applied_coupon': applied_coupon,
        'form': form,
        'userprofile': userprofile,
        'GOOGLE_MAPS_API_KEY': google_maps_key,
    }
    return render(request, 'store/checkout.html', context)
