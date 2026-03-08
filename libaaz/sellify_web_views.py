"""
Sellify Web App Views — matches mobile app layout and logic.
All pages under /app/ extend base_sellify.html and use Sellify styling.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib import auth
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q

from category.models import Category
from store.models import Compare, Product, ProductGallery, ReviewRating, Wishlist
from carts.views import _cart_id, _get_cart_totals
from carts.models import Cart, CartItem
from orders.models import Order, OrderProduct
from orders.forms import OrderForm
from accounts.forms import RegistrationForm


def _sellify_redirect(referrer=None, default="/app/"):
    """Redirect back to /app/ when coming from Sellify app."""
    ref = referrer or ""
    if "/app/" in ref:
        return "/app/"
    return default


def _wishlist_queryset(request):
    """Wishlist items for user or guest (session_key)."""
    if request.user.is_authenticated:
        return Wishlist.objects.filter(user=request.user)
    sk = _get_session_key(request)
    if not sk:
        return Wishlist.objects.none()
    return Wishlist.objects.filter(session_key=sk)


def _compare_queryset(request):
    """Compare items for user or guest."""
    if request.user.is_authenticated:
        return Compare.objects.filter(user=request.user)
    sk = _get_session_key(request)
    if not sk:
        return Compare.objects.none()
    return Compare.objects.filter(session_key=sk)


def _get_session_key(request):
    """Session key for guest wishlist/compare (matches carts)."""
    session = getattr(request, "session", None)
    if session:
        if not session.session_key:
            session.create()
        return session.session_key
    return None


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------
def sellify_app_home(request):
    """Sellify-style web app home — matches mobile app layout."""
    from libaaz.views import sellify_app_home as _home
    return _home(request)


# ---------------------------------------------------------------------------
# Product Detail
# ---------------------------------------------------------------------------
def sellify_product_detail(request, id):
    """Product detail by ID, Sellify template."""
    single_product = get_object_or_404(Product, id=id, is_available=True)
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        in_cart = CartItem.objects.filter(cart=cart, product=single_product, is_active=True).exists()
    except (Cart.DoesNotExist, Exception):
        in_cart = False
    if request.user.is_authenticated:
        in_cart = in_cart or CartItem.objects.filter(user=request.user, product=single_product, is_active=True).exists()

    orderproduct = None
    if request.user.is_authenticated:
        orderproduct = OrderProduct.objects.filter(user=request.user, product=single_product).exists()

    reviews = ReviewRating.objects.filter(product=single_product, status=True).order_by("-created_at")
    product_gallery = ProductGallery.objects.filter(product=single_product)

    context = {
        "single_product": single_product,
        "in_cart": in_cart,
        "orderproduct": orderproduct,
        "reviews": reviews,
        "product_gallery": product_gallery,
    }
    return render(request, "sellify_web/product_detail.html", context)


def sellify_submit_review(request, product_id):
    """Submit review from product detail; redirect back to /app/product/<id>/."""
    product = get_object_or_404(Product, id=product_id)
    product_url = f"/app/product/{product.id}/"
    if request.method != "POST":
        return redirect(product_url)

    rating_val = request.POST.get("rating")
    review_text = (request.POST.get("review") or "").strip()
    try:
        rating_float = float(rating_val) if rating_val else 0.0
    except (TypeError, ValueError):
        rating_float = 0.0

    if rating_float < 1 or rating_float > 5 or not review_text:
        messages.error(request, "Please provide a rating (1–5) and review text.")
        return redirect(product_url)

    if request.user.is_authenticated:
        review, created = ReviewRating.objects.get_or_create(
            user=request.user, product_id=product_id,
            defaults={
                "subject": request.POST.get("subject", "") or "Review",
                "review": review_text,
                "rating": rating_float,
                "ip": request.META.get("REMOTE_ADDR", "")[:20],
                "reviewer_name": request.user.get_full_name() or request.user.email,
                "reviewer_email": request.user.email,
            },
        )
        if not created:
            review.rating = rating_float
            review.review = review_text
            review.subject = request.POST.get("subject", "") or review.subject or "Review"
            review.save()
        messages.success(request, "Thank you! Your review has been submitted.")
    else:
        guest_email = (request.POST.get("reviewer_email") or "").strip().lower()
        guest_name = (request.POST.get("reviewer_name") or "").strip()
        if not guest_email:
            messages.error(request, "Please enter your email to submit a review.")
            return redirect(product_url)
        existing = ReviewRating.objects.filter(
            user__isnull=True, reviewer_email=guest_email, product_id=product_id
        ).first()
        if existing:
            existing.rating = rating_float
            existing.review = review_text
            existing.subject = request.POST.get("subject", "") or existing.subject or "Review"
            if guest_name:
                existing.reviewer_name = guest_name
            existing.save()
        else:
            ReviewRating.objects.create(
                product_id=product_id,
                user=None,
                reviewer_name=guest_name or guest_email.split("@")[0],
                reviewer_email=guest_email,
                subject=request.POST.get("subject", "") or "Review",
                review=review_text,
                rating=rating_float,
                ip=request.META.get("REMOTE_ADDR", "")[:20],
            )
        messages.success(request, "Thank you! Your review has been submitted.")

    return redirect(product_url)


# ---------------------------------------------------------------------------
# Cart
# ---------------------------------------------------------------------------
def sellify_cart(request):
    """Cart page with SellifyCartItem layout."""
    total, quantity, tax, grand_total, discount, applied_coupon, cart_items = _get_cart_totals(request)
    context = {
        "total": total,
        "quantity": quantity,
        "cart_items": cart_items or [],
        "tax": tax,
        "grand_total": grand_total,
        "discount": discount,
        "applied_coupon": applied_coupon,
    }
    return render(request, "sellify_web/cart.html", context)


# ---------------------------------------------------------------------------
# Wishlist
# ---------------------------------------------------------------------------
def sellify_wishlist(request):
    """Wishlist page with cart-style rows. Supports guest via session_key."""
    items = _wishlist_queryset(request).select_related("product", "product__category").order_by("-created_at")
    return render(request, "sellify_web/wishlist.html", {"wishlist_items": items})


def sellify_wishlist_add(request, product_id):
    """Add to wishlist. Redirects to /app/ when coming from /app/."""
    product = get_object_or_404(Product, id=product_id, is_available=True)
    if request.user.is_authenticated:
        Wishlist.objects.get_or_create(user=request.user, product=product, defaults={"session_key": ""})
    else:
        sk = _get_session_key(request)
        if sk:
            Wishlist.objects.get_or_create(session_key=sk, product=product, defaults={"user": None})
        else:
            messages.error(request, "Please sign in to add to wishlist.")
            return redirect("/app/login/?next=/app/wishlist/")
    messages.success(request, "Added to wishlist.")
    next_url = request.GET.get("next", "/app/")
    return redirect(next_url if next_url.startswith("/") else "/app/")


def sellify_wishlist_remove(request, product_id):
    """Remove from wishlist."""
    product = get_object_or_404(Product, id=product_id)
    if request.user.is_authenticated:
        Wishlist.objects.filter(user=request.user, product=product).delete()
    else:
        sk = _get_session_key(request)
        if sk:
            Wishlist.objects.filter(session_key=sk, product=product).delete()
    messages.success(request, "Removed from wishlist.")
    return redirect("/app/wishlist/")


# ---------------------------------------------------------------------------
# Compare
# ---------------------------------------------------------------------------
def sellify_compare(request):
    """Compare page with cart-style cards."""
    if request.user.is_authenticated:
        compare_qs = _compare_queryset(request).select_related("product", "product__category").order_by("-created_at")
        compare_products = [c.product for c in compare_qs]
    else:
        compare_qs = _compare_queryset(request).select_related("product", "product__category").order_by("-created_at")
        compare_products = [c.product for c in compare_qs]
    return render(request, "sellify_web/compare.html", {"compare_products": compare_products})


def sellify_compare_add(request, product_id):
    """Add to compare. Redirects to /app/compare/ when from /app/."""
    product = get_object_or_404(Product, id=product_id, is_available=True)
    if request.user.is_authenticated:
        current_count = Compare.objects.filter(user=request.user).count()
        if current_count >= 4 and not Compare.objects.filter(user=request.user, product=product).exists():
            messages.error(request, "You can compare up to 4 products.")
            return redirect("/app/compare/")
        Compare.objects.get_or_create(user=request.user, product=product, defaults={"session_key": ""})
    else:
        sk = _get_session_key(request)
        if not sk:
            messages.error(request, "Please sign in to add to compare.")
            return redirect("/app/login/?next=/app/compare/")
        current_count = Compare.objects.filter(session_key=sk).count()
        if current_count >= 4 and not Compare.objects.filter(session_key=sk, product=product).exists():
            messages.error(request, "You can compare up to 4 products.")
            return redirect("/app/compare/")
        Compare.objects.get_or_create(session_key=sk, product=product, defaults={"user": None})
    messages.success(request, "Added to compare.")
    next_url = request.GET.get("next", "/app/")
    return redirect(next_url if next_url.startswith("/") else "/app/")


def sellify_compare_remove(request, product_id):
    """Remove from compare."""
    if request.user.is_authenticated:
        Compare.objects.filter(user=request.user, product_id=product_id).delete()
    else:
        sk = _get_session_key(request)
        if sk:
            Compare.objects.filter(session_key=sk, product_id=product_id).delete()
    messages.success(request, "Removed from compare.")
    return redirect("/app/compare/")


def sellify_compare_clear(request):
    """Clear compare list."""
    if request.user.is_authenticated:
        Compare.objects.filter(user=request.user).delete()
    else:
        sk = _get_session_key(request)
        if sk:
            Compare.objects.filter(session_key=sk).delete()
    messages.success(request, "Compare list cleared.")
    return redirect("/app/compare/")


# ---------------------------------------------------------------------------
# Checkout
# ---------------------------------------------------------------------------
def sellify_checkout(request):
    """Checkout form — guest allowed, email required. Reuses orders logic."""
    from accounts.models import UserProfile
    from django.conf import settings

    total, quantity, tax, grand_total, discount, applied_coupon, cart_items = _get_cart_totals(request)
    if not cart_items:
        return redirect("/app/cart/")

    userprofile = None
    initial = {}
    if request.user.is_authenticated:
        try:
            userprofile = UserProfile.objects.get(user=request.user)
        except UserProfile.DoesNotExist:
            pass
        initial = {
            "first_name": request.user.first_name or "",
            "last_name": request.user.last_name or "",
            "email": request.user.email or "",
            "phone": getattr(request.user, "phone_number", "") or "",
        }
        if userprofile:
            initial.update({
                "address_line_1": userprofile.address_line_1 or "",
                "address_line_2": userprofile.address_line_2 or "",
                "city": userprofile.city or "",
                "state": userprofile.state or "",
                "country": userprofile.country or "",
            })
    else:
        initial["email"] = request.session.get("last_order_email", "")

    form = OrderForm(initial=initial)
    google_maps_key = getattr(settings, "GOOGLE_MAPS_API_KEY", "") or ""

    context = {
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
    return render(request, "sellify_web/checkout.html", context)


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------
def sellify_orders(request):
    """Orders list: guest = email lookup form; user = their orders."""
    if request.user.is_authenticated:
        orders = Order.objects.filter(user=request.user, is_ordered=True).order_by("-created_at")
        return render(request, "sellify_web/orders.html", {"orders": orders})

    # Guest: show email form or lookup
    email = (request.GET.get("email") or request.session.get("last_order_email") or "").strip().lower()
    orders = []
    if email:
        request.session["last_order_email"] = email
        orders = list(
            Order.objects.filter(email__iexact=email, is_ordered=True).order_by("-created_at")
        )
    return render(request, "sellify_web/orders.html", {"orders": orders, "guest_email": email})


def sellify_order_detail(request, id):
    """Single order view."""
    order = get_object_or_404(Order, id=id, is_ordered=True)
    if request.user.is_authenticated:
        if order.user_id != request.user.id:
            return redirect("/app/orders/")
    else:
        email = (request.GET.get("email") or request.session.get("last_order_email") or "").strip().lower()
        if not email or order.email.lower() != email:
            return redirect("/app/orders/")

    order_items = OrderProduct.objects.filter(order=order).select_related("product")
    subtotal = sum(item.product_price * item.quantity for item in order_items)

    context = {
        "order": order,
        "order_items": order_items,
        "subtotal": subtotal,
    }
    return render(request, "sellify_web/order_detail.html", context)


# ---------------------------------------------------------------------------
# Account
# ---------------------------------------------------------------------------
def sellify_account(request):
    """Account dashboard — matches mobile: guest sees Sign In / Create Account; user sees profile + menu."""
    return render(request, "sellify_web/account.html")


def sellify_logout(request):
    """Logout and redirect to Sellify home."""
    auth.logout(request)
    messages.success(request, "You are logged out.")
    return redirect("/app/")


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------
def sellify_login(request):
    """Login page for Sellify app."""
    if request.user.is_authenticated:
        return redirect("/app/account/")

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        user = auth.authenticate(request, email=email, password=password)
        if user is not None:
            # Merge session cart into user cart (same as accounts.login)
            try:
                from carts.views import _cart_id
                cart = Cart.objects.filter(cart_id=_cart_id(request)).first()
                if cart:
                    cart_items = CartItem.objects.filter(cart=cart)
                    for item in cart_items:
                        item.user = user
                        item.cart = None
                        item.save()
            except Exception:
                pass
            # Merge compare
            try:
                sk = _get_session_key(request)
                if sk:
                    for c in Compare.objects.filter(session_key=sk):
                        Compare.objects.get_or_create(user=user, product=c.product, defaults={"session_key": ""})
                        c.delete()
            except Exception:
                pass

            auth.login(request, user)
            messages.success(request, "You are now logged in.")
            next_url = request.GET.get("next") or request.POST.get("next") or "/app/"
            return redirect(next_url)
        messages.error(request, "Invalid login credentials")

    return render(request, "sellify_web/login.html", {"next": request.GET.get("next", "/app/")})


def sellify_register(request):
    """Register page for Sellify app."""
    from accounts.models import Account, UserProfile

    if request.user.is_authenticated:
        return redirect("/app/account/")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            first_name = form.cleaned_data["first_name"]
            last_name = form.cleaned_data["last_name"]
            phone_number = form.cleaned_data.get("phone_number") or ""
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]
            username = email.split("@")[0]
            user = Account.objects.create_user(
                first_name=first_name, last_name=last_name, email=email,
                username=username, password=password,
            )
            user.phone_number = phone_number
            user.role = Account.Role.CUSTOMER
            user.save()
            UserProfile.objects.get_or_create(user=user, defaults={"profile_picture": "default/default-user.png"})
            messages.success(request, "Registration successful. Please log in.")
            next_url = request.GET.get("next") or request.POST.get("next") or "/app/"
            return redirect(f"/app/login/?next={next_url}")
    else:
        form = RegistrationForm()

    return render(request, "sellify_web/register.html", {"form": form, "next": request.GET.get("next", "/app/")})
