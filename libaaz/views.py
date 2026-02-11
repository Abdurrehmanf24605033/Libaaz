from category.models import Category
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from datetime import date
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from store.models import Compare, Deal, Product, ReviewRating
from category.models import Category
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage

from store.models import Wishlist


def home(request):
    # Featured: all products with pagination
    products_qs = Product.objects.filter(is_available=True).select_related("category").order_by("-created_date")
    per_page_options = [6, 8, 10, 12]
    try:
        per_page = int(request.GET.get("per_page", 8))
        if per_page not in per_page_options:
            per_page = 8
    except (TypeError, ValueError):
        per_page = 8
    paginator = Paginator(products_qs, per_page)
    page = request.GET.get("page")
    try:
        paged_products = paginator.get_page(page)
    except PageNotAnInteger:
        paged_products = paginator.page(1)
    except EmptyPage:
        paged_products = paginator.page(paginator.num_pages)

    get_copy = request.GET.copy()
    if "page" in get_copy:
        get_copy.pop("page")
    if "per_page" in get_copy:
        get_copy.pop("per_page")
    pagination_query_string = get_copy.urlencode()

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

    categories = Category.objects.all()
    reviews = None
    for product in paged_products:
        reviews = ReviewRating.objects.filter(product_id=product.id, status=True)

    # New arrivals carousel (recent 8)
    new_arrivals = list(
        Product.objects.filter(is_available=True)
        .select_related("category")
        .order_by("-created_date")[:8]
    )

    # Popular (top sold) for Popular tab
    try:
        popular_products = list(
            Product.objects.filter(is_available=True)
            .select_related("category")
            .annotate(
                total_sold=Coalesce(
                    Sum(
                        "orderproduct_set__quantity",
                        filter=Q(orderproduct_set__order__is_ordered=True),
                    ),
                    0,
                )
            )
            .order_by("-total_sold", "-created_date")[:12]
        )
    except Exception:
        popular_products = list(
            Product.objects.filter(is_available=True).select_related("category").order_by("-created_date")[:12]
        )

    # New added (recent) for New Added tab
    new_added_products = list(
        Product.objects.filter(is_available=True).select_related("category").order_by("-created_date")[:12]
    )

    today = date.today()
    deals_qs = (
        Deal.objects.filter(is_active=True)
        .filter(Q(start_date__isnull=True) | Q(start_date__lte=today))
        .filter(Q(end_date__isnull=True) | Q(end_date__gte=today))
        .select_related("product", "product__category")
        .order_by("-created_at")
    )
    deals = []
    for key in ("men", "women", "seasonal"):
        d = deals_qs.filter(deal_type=key).first()
        if d:
            deals.append(d)
    if not deals:
        deals = list(deals_qs[:3])

    context = {
        "products": paged_products,
        "reviews": reviews,
        "Categories": categories,
        "popular_products": popular_products,
        "new_added_products": new_added_products,
        "new_arrivals": new_arrivals,
        "deals": deals,
        "pagination_query_string": pagination_query_string,
        "per_page": per_page,
        "per_page_options": per_page_options,
        "paginator_display_pages": paginator_display_pages,
    }
    return render(request, "home.html", context)


def shop(request):
    products = Product.objects.all().filter(is_available=True)
    categories = Category.objects.all()

    context = {
        'products' : products,
        'categories': categories,
    }
    return render(request, 'shop.html', context)



@login_required(login_url="/accounts/login/")
def wishlist_page(request):
    if not request.user.is_authenticated:
        return redirect("/accounts/login/?next=" + request.path)
    items = Wishlist.objects.filter(user=request.user).select_related("product", "product__category").order_by("-created_at")
    return render(request, "wishlist.html", {"wishlist_items": items})


@login_required(login_url="/accounts/login/")
def wishlist_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_available=True)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    messages.success(request, "Added to wishlist.")
    return redirect(request.META.get("HTTP_REFERER", "wishlist_page"))


@login_required(login_url="/accounts/login/")
def wishlist_remove(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.filter(user=request.user, product=product).delete()
    messages.success(request, "Removed from wishlist.")
    return redirect(request.META.get("HTTP_REFERER", "wishlist_page"))


def login_register(request):
    return render(request, 'login-register.html')


def details(request):
    return render(request, 'details.html')


def compare(request):
    # Backward-compatible alias
    return compare_page(request)


def _get_compare_session_ids(request):
    ids = request.session.get("compare_ids", [])
    if not isinstance(ids, list):
        ids = []
    # de-dupe while preserving order
    seen = set()
    cleaned = []
    for x in ids:
        try:
            x = int(x)
        except Exception:
            continue
        if x not in seen:
            seen.add(x)
            cleaned.append(x)
    request.session["compare_ids"] = cleaned
    return cleaned


def compare_page(request):
    if request.user.is_authenticated:
        compare_qs = Compare.objects.filter(user=request.user).select_related("product").order_by("-created_at")
        compare_products = [c.product for c in compare_qs]
    else:
        ids = _get_compare_session_ids(request)
        compare_products = list(Product.objects.filter(id__in=ids))
        # keep session order
        compare_products.sort(key=lambda p: ids.index(p.id) if p.id in ids else 999999)

    return render(request, "compare.html", {"compare_products": compare_products})


def compare_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_available=True)

    # max 4 products in compare
    if request.user.is_authenticated:
        current_count = Compare.objects.filter(user=request.user).count()
        if current_count >= 4 and not Compare.objects.filter(user=request.user, product=product).exists():
            messages.error(request, "You can compare up to 4 products.")
            return redirect(request.META.get("HTTP_REFERER", "compare_page"))
        Compare.objects.get_or_create(user=request.user, product=product)
    else:
        ids = _get_compare_session_ids(request)
        if product.id not in ids and len(ids) >= 4:
            messages.error(request, "You can compare up to 4 products.")
            return redirect(request.META.get("HTTP_REFERER", "compare_page"))
        if product.id not in ids:
            ids.append(product.id)
            request.session["compare_ids"] = ids

    messages.success(request, "Added to compare.")
    # After adding from any product card, take user to compare page
    return redirect("compare_page")


def compare_remove(request, product_id):
    if request.user.is_authenticated:
        Compare.objects.filter(user=request.user, product_id=product_id).delete()
    else:
        ids = _get_compare_session_ids(request)
        ids = [x for x in ids if x != int(product_id)]
        request.session["compare_ids"] = ids
    messages.success(request, "Removed from compare.")
    return redirect(request.META.get("HTTP_REFERER", "compare_page"))


def compare_clear(request):
    if request.user.is_authenticated:
        Compare.objects.filter(user=request.user).delete()
    request.session["compare_ids"] = []
    messages.success(request, "Compare list cleared.")
    return redirect("compare_page")



def compare_move_to_wishlist(request, product_id):
    """
    Move an item from compare -> wishlist (and remove from compare).
    """
    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    Compare.objects.filter(user=request.user, product=product).delete()
    messages.success(request, "Moved to wishlist.")
    return redirect("compare_page")


def checkout(request):
    return render(request, 'checkout.html')


def accounts(request):
    return render(request, 'accounts.html')