from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse, Http404
from django.views.decorators.http import require_GET
from carts.models import CartItem
from .forms import OrderForm
import datetime
from .models import Order, Payment, OrderProduct
import json
from store.models import Product


def _finalize_order(*, user, order, payment_method: str, payment_id: str, status: str, cart_items=None):
    """
    Finalize an order:
    - Create Payment
    - Mark order as ordered
    - Move cart items to OrderProduct (from cart_items or user's cart)
    - Reduce stock
    - Clear cart
    - Send email (only if user is authenticated and has email)
    """
    payment = Payment.objects.create(
        user=user,
        payment_id=payment_id,
        payment_method=payment_method,
        amount_paid=str(order.order_total),
        status=status,
    )

    order.payment = payment
    order.is_ordered = True
    order.save()

    if cart_items is None:
        if user:
            cart_items = CartItem.objects.filter(user=user)
        else:
            cart_items = CartItem.objects.none()
    else:
        cart_items = list(cart_items)
   
    for item in cart_items:
        # MOVE CART ITEMS TO orderproduct 
        orderproduct = OrderProduct.objects.create(
            order=order,
            payment=payment,
            user=user,
            product=item.product,
            quantity=item.quantity,
            product_price=item.product.price,
            ordered=True,
        )
        orderproduct.variations.set(item.variations.all())

        # Reduce stock via inventory service (sets inventory_reserved for cancellation handling)
        from store.services.inventory import reserve_stock_for_order_product
        reserve_stock_for_order_product(orderproduct)

    # Clear cart: delete the same items we iterated (by id if we have a list)
    if cart_items:
        if hasattr(cart_items, 'delete'):
            cart_items.delete()
        else:
            CartItem.objects.filter(id__in=[item.id for item in cart_items]).delete()

    # Order confirmation email (Blueprint Section 11)
    try:
        from core.notifications import notify_order_confirmation
        notify_order_confirmation(order, user=user)
    except Exception:
        pass

    return payment


@login_required(login_url="login")
def payments(request):
    """
    Finalize payment (used by frontend payment buttons).
    Expects JSON: { orderID, transID, payment_method, status }
    """
    body = json.loads(request.body)
    order = get_object_or_404(Order, user=request.user, is_ordered=False, order_number=body["orderID"])
    payment = _finalize_order(
        user=request.user,
        order=order,
        payment_method=body.get("payment_method", "unknown"),
        payment_id=body.get("transID", f"TXN-{order.order_number}"),
        status=body.get("status", "Completed"),
    )
    _increment_coupon_used(order)
    return JsonResponse({"order_number": order.order_number, "transID": payment.payment_id})


def _compute_cart_with_coupon(request, cart_items):
    """Compute total, tax, discount, grand_total and optional coupon from cart + session/POST."""
    total = sum(cart_item.product.price * cart_item.quantity for cart_item in cart_items)
    tax = (2 * total) / 100
    discount = 0
    applied_coupon = None
    code = (request.POST.get("coupon_code") or request.session.get("applied_coupon_code") or "").strip()
    if code:
        from core.models import Coupon
        try:
            coupon = Coupon.objects.get(code__iexact=code, is_active=True)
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
        except Exception:
            pass
    grand_total = max(0, total + tax - discount)
    return total, tax, discount, grand_total, applied_coupon


def _checkout_context(request, form=None):
    """Build context for checkout page (used by both carts.views.checkout and place_order re-render)."""
    from carts.views import _get_cart_totals
    from accounts.models import UserProfile
    from django.conf import settings

    total, quantity, tax, grand_total, discount, applied_coupon, cart_items = _get_cart_totals(request)
    userprofile = None
    try:
        userprofile = UserProfile.objects.get(user=request.user)
    except (UserProfile.DoesNotExist, AttributeError):
        pass
    if form is None:
        initial = {}
        if getattr(request, "user", None):
            initial = {
                "first_name": request.user.first_name or "",
                "last_name": request.user.last_name or "",
                "email": request.user.email or "",
                "phone": getattr(request.user, "phone_number", None) or "",
            }
        if userprofile:
            initial.update({
                "address_line_1": userprofile.address_line_1 or "",
                "address_line_2": userprofile.address_line_2 or "",
                "city": userprofile.city or "",
                "state": userprofile.state or "",
                "country": userprofile.country or "",
            })
        form = OrderForm(initial=initial)
    google_maps_key = getattr(settings, "GOOGLE_MAPS_API_KEY", "") or ""
    return {
        "total": total,
        "quantity": quantity,
        "cart_items": cart_items or [],
        "tax": tax,
        "grand_total": grand_total,
        "discount": discount,
        "applied_coupon": applied_coupon,
        "form": form,
        "userprofile": userprofile,
        "GOOGLE_MAPS_API_KEY": google_maps_key,
    }


def place_order(request, total=0, quantity=0):
    from carts.views import _get_cart_totals
    total, quantity, tax, discount, grand_total, applied_coupon, cart_items = _get_cart_totals(request)
    cart_items = cart_items or []
    if not cart_items:
        return redirect("store")

    total, tax, discount, grand_total, applied_coupon = _compute_cart_with_coupon(request, cart_items)

    current_user = request.user if request.user.is_authenticated else None

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            # Create or get customer account from checkout so they appear in dashboard users
            email = (form.cleaned_data.get("email") or "").strip()
            full_name = (form.cleaned_data.get("first_name") or "").strip()
            parts = full_name.split(None, 1)
            first_name = parts[0] if parts else ""
            last_name = (form.cleaned_data.get("last_name") or (parts[1] if len(parts) > 1 else "")).strip()
            phone = (form.cleaned_data.get("phone") or "")[:50]
            if not current_user and email:
                from accounts.models import Account
                norm_email = Account.objects.normalize_email(email)
                account = Account.objects.filter(email__iexact=norm_email).first()
                if account:
                    account.first_name = first_name or account.first_name
                    account.last_name = last_name or account.last_name
                    account.phone_number = phone or account.phone_number
                    account.save(update_fields=["first_name", "last_name", "phone_number"])
                    current_user = account
                else:
                    username_base = (norm_email.split("@")[0] or "cust").replace(".", "_")[:40]
                    username = username_base
                    idx = 0
                    while Account.objects.filter(username=username).exists():
                        idx += 1
                        username = f"{username_base}_{idx}"[:50]
                    current_user = Account.objects.create_user(
                        first_name=first_name or "Customer",
                        last_name=last_name or "",
                        username=username,
                        email=norm_email,
                        password=None,
                    )
                    current_user.set_unusable_password()
                    current_user.phone_number = phone or ""
                    current_user.role = Account.Role.CUSTOMER
                    current_user.is_active = True
                    current_user.save(update_fields=["phone_number", "role", "is_active"])
            data = Order()
            data.user = current_user
            data.first_name = first_name
            data.last_name = last_name
            data.phone = phone
            data.email = email
            data.address_line_1 = form.cleaned_data["address_line_1"]
            data.address_line_2 = form.cleaned_data.get("address_line_2") or ""
            data.country = form.cleaned_data.get("country") or ""
            data.state = form.cleaned_data.get("state") or ""
            data.city = form.cleaned_data.get("city") or ""
            data.order_note = form.cleaned_data.get("order_note") or ""
            data.address_lat = form.cleaned_data.get("address_lat")
            data.address_lng = form.cleaned_data.get("address_lng")
            data.order_total = grand_total
            data.tax = tax
            data.discount_amount = discount
            data.coupon_code = applied_coupon.code if applied_coupon else ""
            data.ip = request.META.get("REMOTE_ADDR", "")[:20]
            data.save()
            yr = int(datetime.date.today().strftime("%Y"))
            dt = int(datetime.date.today().strftime("%d"))
            mt = int(datetime.date.today().strftime("%m"))
            current_date = datetime.date(yr, mt, dt).strftime("%Y%m%d")
            order_number = current_date + str(data.id)
            data.order_number = order_number
            data.save()

            order = Order.objects.get(order_number=order_number, is_ordered=False)
            payment_method = request.POST.get("payment_method", "COD")

            # Clear session coupon once order is placed
            request.session.pop("applied_coupon_code", None)

            # Store email for guest order lookup (Sellify /app/orders/)
            if email:
                request.session["last_order_email"] = email

            # COD: finalize immediately
            next_param = request.POST.get("next", "").strip()
            next_qs = f"&next={next_param}" if next_param else ""

            if payment_method == "COD":
                payment = _finalize_order(
                    user=current_user,
                    order=order,
                    payment_method=payment_method,
                    payment_id=f"{payment_method}-{order.order_number}",
                    status="Pending",
                    cart_items=cart_items,
                )
                if applied_coupon:
                    _increment_coupon_used(applied_coupon)
                return redirect(f"/orders/order_complete/?order_number={order.order_number}&payment_id={payment.payment_id}{next_qs}")

            # BANK: redirect to bank transfer instructions page
            if payment_method == "BANK":
                return redirect("bank_transfer_instructions", order_number=order.order_number)

            # PAYPAL / EASYPAISA: show payment page with redirect buttons
            try:
                from core.models import Setting
                paypal_url = Setting.objects.filter(key="paypal_redirect_url").first()
                easypaisa_url = Setting.objects.filter(key="easy_paisa_redirect_url").first()
                bank_name = Setting.objects.filter(key="bank_name").first()
                bank_account = Setting.objects.filter(key="bank_account").first()
                bank_iban = Setting.objects.filter(key="bank_iban").first()
                bank_instructions = Setting.objects.filter(key="bank_instructions").first()
            except Exception:
                paypal_url = easypaisa_url = bank_name = bank_account = bank_iban = bank_instructions = None
            context = {
                "order": order,
                "cart_items": cart_items,
                "total": total,
                "tax": tax,
                "grand_total": grand_total,
                "payment_method": payment_method,
                "paypal_redirect_url": paypal_url.value if paypal_url else "",
                "easy_paisa_redirect_url": easypaisa_url.value if easypaisa_url else "",
            }
            return render(request, "orders/payments.html", context)
        # Form invalid: re-render checkout with errors so user can fix
        context = _checkout_context(request, form=form)
        return render(request, "store/checkout.html", context)
    return redirect("checkout")


def _increment_coupon_used(coupon_or_order):
    """Increment coupon used_count. Pass Coupon instance or Order (uses order.coupon_code)."""
    try:
        if hasattr(coupon_or_order, "used_count"):
            coupon_or_order.used_count += 1
            coupon_or_order.save(update_fields=["used_count", "updated_at"])
        elif hasattr(coupon_or_order, "coupon_code") and coupon_or_order.coupon_code:
            from core.models import Coupon
            c = Coupon.objects.filter(code__iexact=coupon_or_order.coupon_code).first()
            if c:
                c.used_count += 1
                c.save(update_fields=["used_count", "updated_at"])
    except Exception:
        pass


@login_required(login_url="login")
def bank_transfer_instructions(request, order_number):
    """Show bank details and 'I have transferred' button; on confirm, finalize order."""
    order = get_object_or_404(Order, user=request.user, is_ordered=False, order_number=order_number)
    from core.models import Setting
    bank_name = _get_setting("bank_name", "Your Bank Name")
    bank_account = _get_setting("bank_account", "Account # 1234567890")
    bank_iban = _get_setting("bank_iban", "IBAN / Sort code")
    bank_instructions = _get_setting("bank_instructions", "Please transfer the order amount and use order number as reference.")
    context = {
        "order": order,
        "bank_name": bank_name,
        "bank_account": bank_account,
        "bank_iban": bank_iban,
        "bank_instructions": bank_instructions,
    }
    return render(request, "orders/bank_transfer.html", context)


def _get_setting(key, default=""):
    try:
        from core.models import Setting
        return Setting.objects.get(key=key).value
    except Exception:
        return default


@login_required(login_url="login")
def confirm_bank_transfer(request, order_number):
    """User confirms they have transferred; finalize order and redirect to complete."""
    if request.method != "POST":
        return redirect("checkout")
    order = Order.objects.filter(user=request.user, order_number=order_number).first()
    if not order:
        raise Http404("No Order matches the given query.")
    if order.is_ordered:
        return redirect(f"/orders/order_complete/?order_number={order.order_number}&payment_id=BANK-{order.order_number}")
    payment = _finalize_order(
        user=request.user,
        order=order,
        payment_method="BANK",
        payment_id=f"BANK-{order.order_number}",
        status="Pending",
    )
    _increment_coupon_used(order)
    return redirect(f"/orders/order_complete/?order_number={order.order_number}&payment_id={payment.payment_id}")


def order_complete(request):
    order_number = request.GET.get('order_number')
    transID = request.GET.get('payment_id')

    try:
        order = Order.objects.get(order_number=order_number, is_ordered=True)
        ordered_products = OrderProduct.objects.filter(order_id=order.id)

        subtotal = 0
        for i in ordered_products:
            subtotal += i.product_price * i.quantity

        payment = Payment.objects.get(payment_id=transID)

        scan_url = ""
        try:
            from django.urls import reverse
            scan_url = request.build_absolute_uri(
                reverse("dashboard:scan_delivery") + "?order_number=" + order.order_number
            )
        except Exception:
            pass

        context = {
            'order': order,
            'ordered_products': ordered_products,
            'order_number': order.order_number,
            'transID': payment.payment_id,
            'payment': payment,
            'subtotal': subtotal,
            'scan_url': scan_url,
        }
        return render(request, 'orders/order_complete.html', context)
    except (Payment.DoesNotExist, Order.DoesNotExist):
        return redirect('home')


@require_GET
def order_status_api(request, order_number):
    """AJAX endpoint — returns current order status for live stepper polling."""
    try:
        order = Order.objects.only('status', 'order_number').get(
            order_number=order_number, is_ordered=True
        )
        return JsonResponse({'status': order.status, 'order_number': order.order_number})
    except Order.DoesNotExist:
        return JsonResponse({'error': 'not found'}, status=404)