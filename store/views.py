from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, ReviewRating, ProductGallery
from category.models import Category
from carts.models import CartItem
from django.db.models import Q

from carts.views import _cart_id
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.http import HttpResponse
from .forms import ReviewForm
from django.contrib import messages
from orders.models import OrderProduct


def store(request, category_slug=None):
    from .models import Variation

    categories = None
    products = Product.objects.filter(is_available=True).select_related("category").order_by("id")

    # Category via URL: /store/category/<slug>/
    if category_slug is not None:
        categories = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=categories)

    # Category via query params (multiple)
    category_list = request.GET.getlist("category")
    if category_list:
        products = products.filter(category__slug__in=category_list)

    # Keyword search
    keyword = request.GET.get("keyword", "").strip()
    if keyword:
        products = products.filter(
            Q(product_name__icontains=keyword)
            | Q(description__icontains=keyword)
            | Q(category__category_name__icontains=keyword)
        )

    # Price range
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    try:
        if min_price:
            products = products.filter(price__gte=int(min_price))
        if max_price:
            products = products.filter(price__lte=int(max_price))
    except (TypeError, ValueError):
        pass

    # Color filter (multiple) - from Variation
    color_list = request.GET.getlist("color")
    if color_list:
        products = products.filter(
            variation__variation_category="color",
            variation__variation_value__in=color_list,
            variation__is_active=True,
        ).distinct()

    # Size filter (multiple) - from Variation
    size_list = request.GET.getlist("size")
    if size_list:
        products = products.filter(
            variation__variation_category="size",
            variation__variation_value__in=size_list,
            variation__is_active=True,
        ).distinct()

    per_page_options = [8, 10, 12, 24]
    try:
        per_page = int(request.GET.get("per_page", 12))
        if per_page not in per_page_options:
            per_page = 12
    except (TypeError, ValueError):
        per_page = 12
    paginator = Paginator(products, per_page)
    page = request.GET.get("page")
    paged_products = paginator.get_page(page)
    product_count = products.count()

    # Query string for pagination links (preserve filters, exclude page and per_page)
    get_copy = request.GET.copy()
    if "page" in get_copy:
        get_copy.pop("page")
    if "per_page" in get_copy:
        get_copy.pop("per_page")
    pagination_query_string = get_copy.urlencode()

    # Page numbers to display (max 5–7 around current)
    num_pages = paginator.num_pages
    current = paged_products.number
    if num_pages <= 7:
        paginator_display_pages = list(range(1, num_pages + 1))
    else:
        low = max(1, current - 2)
        high = min(num_pages, current + 2)
        if low <= 2:
            high = min(num_pages, 5)
        if high >= num_pages - 1:
            low = max(1, num_pages - 4)
        paginator_display_pages = list(range(low, high + 1))

    # Available colors and sizes for filter sidebar (from DB)
    available_colors = list(
        Variation.objects.filter(variation_category="color", is_active=True)
        .values_list("variation_value", flat=True)
        .distinct()
    )
    available_sizes = list(
        Variation.objects.filter(variation_category="size", is_active=True)
        .values_list("variation_value", flat=True)
        .distinct()
    )
    if not available_colors:
        available_colors = ["Black", "White", "Red", "Blue", "Green", "Grey"]
    if not available_sizes:
        available_sizes = ["XS", "S", "M", "L", "XL", "XXL"]

    context = {
        "products": paged_products,
        "product_count": product_count,
        "keyword": keyword,
        "min_price": min_price or "",
        "max_price": max_price or "",
        "category_filter": category_list,
        "color_filter": color_list,
        "size_filter": size_list,
        "available_colors": available_colors,
        "available_sizes": available_sizes,
        "pagination_query_string": pagination_query_string,
        "per_page": per_page,
        "per_page_options": per_page_options,
        "paginator_display_pages": paginator_display_pages,
        "scroll_position": request.GET.get("scroll"),
    }
    return render(request, "store/store.html", context)


def product_detail(request, category_slug, product_slug):
    try:
        single_product = Product.objects.get(category__slug=category_slug, slug=product_slug)
        in_cart = CartItem.objects.filter(cart__cart_id=_cart_id(request), product=single_product).exists()
    except Exception as e:
        raise e

    if request.user.is_authenticated:
        try:
            orderproduct = OrderProduct.objects.filter(user=request.user, product_id=single_product.id).exists()
        except OrderProduct.DoesNotExist:
            orderproduct = None
    else:
        orderproduct = None

    # Get the reviews
    reviews = ReviewRating.objects.filter(product_id=single_product.id, status=True)

    # Get the product gallery
    product_gallery = ProductGallery.objects.filter(product_id=single_product.id)

    context = {
        'single_product': single_product,
        'in_cart'       : in_cart,
        'orderproduct': orderproduct,
        'reviews': reviews,
        'product_gallery': product_gallery,
    }
    return render(request, 'store/product_detail.html', context)


def search(request):
    # Search uses the same logic as store() (keyword/category/price)
    return store(request, category_slug=None)


def submit_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product_url = product.get_url()
    if request.method != 'POST':
        return redirect(product_url)

    rating_val = request.POST.get('rating')
    review_text = request.POST.get('review', '').strip()
    try:
        rating_float = float(rating_val) if rating_val else 0.0
    except (TypeError, ValueError):
        rating_float = 0.0

    if rating_float < 1 or rating_float > 5 or not review_text:
        messages.error(request, 'Please provide a rating (1–5) and review text.')
        return redirect(product_url)

    if request.user.is_authenticated:
        # Logged-in user: update existing or create new
        review, created = ReviewRating.objects.get_or_create(
            user=request.user, product_id=product_id,
            defaults={
                'subject': request.POST.get('subject', '') or 'Review',
                'review': review_text,
                'rating': rating_float,
                'ip': request.META.get('REMOTE_ADDR', '')[:20],
                'reviewer_name': request.user.get_full_name() or request.user.email,
                'reviewer_email': request.user.email,
            }
        )
        if not created:
            review.rating = rating_float
            review.review = review_text
            review.subject = request.POST.get('subject', '') or review.subject or 'Review'
            review.save()
            messages.success(request, 'Thank you! Your review has been updated.')
        else:
            messages.success(request, 'Thank you! Your review has been submitted.')
    else:
        # Guest user: email is required identifier
        guest_email = request.POST.get('reviewer_email', '').strip().lower()
        guest_name = request.POST.get('reviewer_name', '').strip()
        if not guest_email:
            messages.error(request, 'Please enter your email to submit a review.')
            return redirect(product_url)
        # Check if this email already reviewed this product
        existing = ReviewRating.objects.filter(
            user__isnull=True, reviewer_email=guest_email, product_id=product_id
        ).first()
        if existing:
            existing.rating = rating_float
            existing.review = review_text
            existing.subject = request.POST.get('subject', '') or existing.subject or 'Review'
            if guest_name:
                existing.reviewer_name = guest_name
            existing.save()
            messages.success(request, 'Thank you! Your review has been updated.')
        else:
            ReviewRating.objects.create(
                product_id=product_id,
                user=None,
                reviewer_name=guest_name or guest_email.split('@')[0],
                reviewer_email=guest_email,
                subject=request.POST.get('subject', '') or 'Review',
                review=review_text,
                rating=rating_float,
                ip=request.META.get('REMOTE_ADDR', '')[:20],
            )
            messages.success(request, 'Thank you! Your review has been submitted.')

    return redirect(product_url)
            
