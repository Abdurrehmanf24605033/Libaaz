from category.models import Category
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from datetime import date
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone
from core.models import Setting
from store.models import Compare, Deal, HeroSliderProduct, Product, ReviewRating, TeamMember, MegaSale
from category.models import Category
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage

from store.models import Wishlist


def _current_season():
    """Return the current season name based on month."""
    month = date.today().month
    if month in (3, 4, 5):
        return 'spring'
    elif month in (6, 7, 8):
        return 'summer'
    elif month in (9, 10, 11):
        return 'autumn'
    else:
        return 'winter'


def home(request):
    """
    Home page view. Called when the user visits the site root (e.g. /).

    CONCEPT - View: This function receives the HTTP request, loads data from the
    database (products, categories, reviews, etc.), and RETURNS an HTTP response
    (the rendered HTML page). The return at the end is what the browser receives.

    LOGIC: 1) Build product queryset with pagination. 2) Load categories, reviews,
    new arrivals, popular products, hero slider. 3) Pass all as 'context' to the
    template. 4) Return render(...) = send the filled HTML back to the browser.
    """
    # Queryset: all available products, join category (select_related = one DB hit), newest first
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
    reviews = list(
        ReviewRating.objects.filter(status=True)
        .select_related("user", "product", "product__category")
        .order_by("-created_at")[:12]
    )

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

    # Hero slider products (homepage sale slider)
    hero_slider_items = list(
        HeroSliderProduct.objects.filter(is_active=True)
        .select_related("product", "product__category")
        .order_by("sort_order", "id")
    )
    # Fallback: if no hero items, use top popular or featured products so slider always shows
    if not hero_slider_items:
        fallback_products = popular_products[:10] if popular_products else list(paged_products.object_list[:10])
        if fallback_products:
            class _FallbackHeroItem:
                def __init__(self, product, discount_percent=0):
                    self.product = product
                    self.discount_percent = discount_percent

                def sale_price(self):
                    if self.discount_percent:
                        return int(max(0, self.product.price - self.product.price * self.discount_percent / 100))
                    return self.product.price

                def original_price(self):
                    return self.product.price

            hero_slider_items = [_FallbackHeroItem(p) for p in fallback_products]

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

    # Showcase sections – 4 curated product lists (3 each)
    hot_releases = list(
        Product.objects.filter(is_available=True)
        .select_related("category")
        .order_by("-created_date")[:3]
    )

    top_selling_showcase = list(
        Product.objects.filter(is_available=True)
        .select_related("category")
        .annotate(
            total_sold=Coalesce(
                Sum(
                    "orderproduct__quantity",
                    filter=Q(orderproduct__order__is_ordered=True),
                ),
                0,
            )
        )
        .order_by("-total_sold", "-created_date")[:3]
    )

    deals_outlet_showcase = list(
        Product.objects.filter(is_available=True)
        .select_related("category")
        .order_by("-price")[:3]
    )

    trendy_showcase = list(
        Product.objects.filter(is_available=True)
        .select_related("category")
        .order_by("?")[:3]
    )

    # Team Members (active, ordered)
    team_members = list(TeamMember.objects.filter(is_active=True).order_by('sort_order', 'id')[:4])

    # Seasonal Collection — products matching current season
    current_season = _current_season()
    seasonal_products = list(
        Product.objects.filter(is_available=True, season=current_season)
        .select_related('category')
        .order_by('-created_date')[:12]
    )

    # Mega Sale — get currently active deal
    now = timezone.now()
    mega_sale = (
        MegaSale.objects.filter(is_active=True)
        .filter(Q(start_date__isnull=True) | Q(start_date__lte=now))
        .filter(Q(end_date__isnull=True) | Q(end_date__gte=now))
        .prefetch_related('featured_products__category')
        .order_by('-created_at')
        .first()
    )
    mega_sale_products = list(mega_sale.featured_products.filter(is_available=True).select_related('category')[:6]) if mega_sale else []

    def _get_setting(key, default=""):
        try:
            return Setting.objects.get(key=key).value
        except Setting.DoesNotExist:
            return default

    hero_countdown_end = _get_setting("hero_slider_countdown_end", "")
    hero_badge_main = _get_setting("hero_slider_badge_main", "MEGA SALE")
    hero_badge_sub = _get_setting("hero_slider_badge_sub", "60% OFF")

    context = {
        "products": paged_products,
        "reviews": reviews,
        "Categories": categories,
        "hero_slider_items": hero_slider_items,
        "hero_countdown_end": hero_countdown_end,
        "hero_badge_main": hero_badge_main,
        "hero_badge_sub": hero_badge_sub,
        "popular_products": popular_products,
        "new_added_products": new_added_products,
        "new_arrivals": new_arrivals,
        "deals": deals,
        "pagination_query_string": pagination_query_string,
        "per_page": per_page,
        "per_page_options": per_page_options,
        "paginator_display_pages": paginator_display_pages,
        "scroll_position": request.GET.get("scroll"),
        "hot_releases": hot_releases,
        "top_selling_showcase": top_selling_showcase,
        "deals_outlet_showcase": deals_outlet_showcase,
        "trendy_showcase": trendy_showcase,
        "team_members": team_members,
        "seasonal_products": seasonal_products,
        "current_season": current_season,
        "mega_sale": mega_sale,
        "mega_sale_products": mega_sale_products,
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




def wishlist_page(request):
    if not request.user.is_authenticated:
        return redirect("/accounts/login/?next=" + request.path)
    items = Wishlist.objects.filter(user=request.user).select_related("product", "product__category").order_by("-created_at")
    return render(request, "wishlist.html", {"wishlist_items": items})



def wishlist_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_available=True)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    messages.success(request, "Added to wishlist.")
    return redirect(request.META.get("HTTP_REFERER", "wishlist_page"))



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


def team_member_detail(request, slug):
    member = get_object_or_404(TeamMember, slug=slug, is_active=True)
    other_members = TeamMember.objects.filter(is_active=True).exclude(id=member.id).order_by('sort_order')[:3]
    return render(request, 'team_member_detail.html', {'member': member, 'other_members': other_members})


def sellify_app_home(request):
    """Sellify-style web app home — matches mobile app layout."""
    base_qs = Product.objects.filter(is_available=True).select_related("category")
    categories = list(Category.objects.all())

    # Showcase sections (same logic as API)
    hot_releases = list(base_qs.order_by("-created_date")[:3])
    deals_outlet_showcase = list(base_qs.order_by("-price")[:3])
    try:
        trendy_showcase = list(
            base_qs.order_by("?")[:3]
        )
    except Exception:
        trendy_showcase = list(base_qs.order_by("-created_date")[:3])

    # Product grid with category filter
    category_slug = request.GET.get("category", "").strip()
    current_category = None
    if category_slug:
        try:
            current_category = Category.objects.get(slug=category_slug)
            base_qs = base_qs.filter(category=current_category)
        except Category.DoesNotExist:
            pass

    # Keyword search (header search bar)
    keyword = request.GET.get("keyword", "").strip() or request.GET.get("q", "").strip()
    if keyword:
        from django.db.models import Q
        base_qs = base_qs.filter(
            Q(product_name__icontains=keyword) | Q(description__icontains=keyword)
        )

    products_qs = base_qs.order_by("-created_date")
    paginator = Paginator(products_qs, 12)
    page = request.GET.get("page", 1)
    try:
        products = paginator.page(page)
    except (PageNotAnInteger, EmptyPage):
        products = paginator.page(1)

    return render(request, "sellify_web/home.html", {
        "hot_releases": hot_releases,
        "deals_outlet_showcase": deals_outlet_showcase,
        "trendy_showcase": trendy_showcase,
        "categories": categories,
        "products": products,
        "current_category": current_category,
        "search_keyword": keyword,
    })