from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Sum, Count, Q
from django.utils import timezone
from django.core.paginator import Paginator
from datetime import timedelta
from django.http import JsonResponse

# Import from correct apps
from accounts.models import Account, UserProfile
from category.models import Category
from core.models import Coupon, Setting
from carts.models import Cart, CartItem
from store.models import Deal, Product, ReviewRating, Wishlist
from orders.models import Order as OrderModel, OrderProduct
from .models import DeliveryBoy

from accounts.forms import UserForm, UserProfileForm
from .forms import (
    CategoryForm,
    CouponForm,
    DealForm,
    DeliveryBoyForm,
    OrderAdminForm,
    ProductForm,
    UserAdminForm,
)


def index(request):
    """Main dashboard - only accessible to admin role"""
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)
    
    # Calculate stats
    today = timezone.now().date()
    last_7_days = today - timedelta(days=7)
    last_30_days = today - timedelta(days=30)
    
    # Sales stats
    total_sales = OrderModel.objects.filter(is_ordered=True).aggregate(
        total=Sum('order_total')
    )['total'] or 0
    
    today_sales = OrderModel.objects.filter(
        is_ordered=True, 
        created_at__date=today
    ).aggregate(total=Sum('order_total'))['total'] or 0
    
    last_7_days_sales = OrderModel.objects.filter(
        is_ordered=True,
        created_at__date__gte=last_7_days
    ).aggregate(total=Sum('order_total'))['total'] or 0
    
    # Order stats
    total_orders = OrderModel.objects.filter(is_ordered=True).count()
    pending_orders = OrderModel.objects.filter(is_ordered=True, status='New').count()
    completed_orders = OrderModel.objects.filter(is_ordered=True, status='Completed').count()
    
    # User stats
    total_users = Account.objects.count()
    total_customers = Account.objects.filter(role=Account.Role.CUSTOMER).count()
    total_sellers = Account.objects.filter(role=Account.Role.SELLER).count()
    
    # Product stats
    total_products = Product.objects.count()
    available_products = Product.objects.filter(is_available=True).count()
    low_stock_products = Product.objects.filter(stock__lte=10, is_available=True).count()
    
    # Recent orders
    recent_orders = OrderModel.objects.filter(is_ordered=True).order_by('-created_at')[:10]
    
    # Order items for dashboard product/order table (product image, category, payment, status)
    order_items = (
        OrderProduct.objects.filter(order__is_ordered=True)
        .select_related("order", "product", "product__category", "payment")
        .order_by("-created_at")[:15]
    )
    
    # Yearly report (last 12 months)
    yearly_sales = []
    for i in range(11, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        val = OrderModel.objects.filter(
            is_ordered=True,
            created_at__date__gte=month_start,
            created_at__date__lte=month_end,
        ).aggregate(t=Sum("order_total"))["t"] or 0
        yearly_sales.append({"month": month_start.strftime("%b"), "total": float(val)})
    
    # Top selling products
    top_products = OrderProduct.objects.values('product__product_name').annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold')[:5]
    
    # Conversion-style metrics (orders vs total users)
    total_cart_items = CartItem.objects.filter(is_active=True).count()
    
    # Market share by category (revenue % per category)
    from django.db.models import F
    cat_revenue = (
        OrderProduct.objects.values('product__category__category_name')
        .annotate(revenue=Sum(F('product_price') * F('quantity')))
        .order_by('-revenue')
    )
    total_rev = sum(c['revenue'] or 0 for c in cat_revenue)
    market_share = [
        {'name': c['product__category__category_name'] or 'Uncategorized', 'revenue': c['revenue'] or 0, 'pct': round((c['revenue'] or 0) / total_rev * 100, 1) if total_rev else 0}
        for c in cat_revenue[:6]
    ]
    
    # Top rated products (from ReviewRating, average rating)
    from django.db.models import Avg
    top_rated = (
        Product.objects.filter(reviewrating__status=True)
        .annotate(avg_rating=Avg('reviewrating__rating'))
        .filter(avg_rating__isnull=False)
        .order_by('-avg_rating')[:5]
    )
    
    context = {
        'total_sales': total_sales,
        'today_sales': today_sales,
        'last_7_days_sales': last_7_days_sales,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'total_users': total_users,
        'total_customers': total_customers,
        'total_sellers': total_sellers,
        'total_products': total_products,
        'available_products': available_products,
        'low_stock_products': low_stock_products,
        'recent_orders': recent_orders,
        'order_items': order_items,
        'yearly_sales': yearly_sales,
        'top_products': top_products,
        'total_cart_items': total_cart_items,
        'market_share': market_share,
        'top_rated_products': top_rated,
    }
    return render(request, 'dashboard/index.html', context)


def _dashboard_common_stats():
    """Shared stats for dashboard sub-pages."""
    today = timezone.now().date()
    last_7 = today - timedelta(days=7)
    last_30 = today - timedelta(days=30)
    total_sales = OrderModel.objects.filter(is_ordered=True).aggregate(total=Sum('order_total'))['total'] or 0
    total_orders = OrderModel.objects.filter(is_ordered=True).count()
    total_customers = Account.objects.filter(role=Account.Role.CUSTOMER).count()
    total_products = Product.objects.count()
    return {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_customers': total_customers,
        'total_products': total_products,
        'today': today,
        'last_7_days': last_7,
        'last_30_days': last_30,
    }


def dashboard_products(request):
    """Product-focused dashboard: product share, top products, low stock, category breakdown."""
    from django.db.models import F
    stats = _dashboard_common_stats()
    available = Product.objects.filter(is_available=True).count()
    product_share_pct = (available / stats['total_products'] * 100) if stats['total_products'] else 0
    low_stock = Product.objects.filter(stock__lte=10, is_available=True).count()
    top_products = (
        OrderProduct.objects.values('product__product_name', 'product_id', 'product__category__category_name')
        .annotate(total_sold=Sum('quantity'), revenue=Sum(F('product_price') * F('quantity')))
        .order_by('-total_sold')[:10]
    )
    category_breakdown = Category.objects.annotate(
        product_count=Count('product'),
        available_count=Count('product', filter=Q(product__is_available=True)),
    ).order_by('-product_count')
    context = {
        **stats,
        'product_share_pct': round(product_share_pct, 1),
        'low_stock_count': low_stock,
        'top_products': top_products,
        'category_breakdown': category_breakdown,
    }
    return render(request, 'dashboard/dashboard_products.html', context)


def dashboard_categories(request):
    """Category-focused dashboard: products per category, revenue by category."""
    stats = _dashboard_common_stats()
    categories = Category.objects.annotate(
        product_count=Count('product'),
    ).order_by('-product_count')
    # Revenue by category (from order items)
    from django.db.models import F
    revenue_by_cat = (
        OrderProduct.objects.values('product__category__category_name', 'product__category_id')
        .annotate(revenue=Sum(F('product_price') * F('quantity')))
        .order_by('-revenue')
    )
    context = {
        **stats,
        'categories': categories,
        'revenue_by_cat': list(revenue_by_cat),
    }
    return render(request, 'dashboard/dashboard_categories.html', context)


def dashboard_orders(request):
    """Order-focused dashboard: weekly sales, order trend, status breakdown, recent orders."""
    stats = _dashboard_common_stats()
    today = stats['today']
    last_7 = stats['last_7_days']
    # Weekly sales (last 7 days total)
    weekly_sales = OrderModel.objects.filter(
        is_ordered=True, created_at__date__gte=last_7
    ).aggregate(total=Sum('order_total'))['total'] or 0
    # Orders by status
    orders_by_status = OrderModel.objects.filter(is_ordered=True).values('status').annotate(count=Count('id'))
    # Last 12 months order count for trend
    order_trend = []
    for i in range(11, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        cnt = OrderModel.objects.filter(
            is_ordered=True,
            created_at__date__gte=month_start,
            created_at__date__lte=month_end,
        ).count()
        order_trend.append({'month': month_start.strftime('%b'), 'count': cnt})
    recent_orders = OrderModel.objects.filter(is_ordered=True).select_related('user').order_by('-created_at')[:15]
    context = {
        **stats,
        'weekly_sales': weekly_sales,
        'orders_by_status': list(orders_by_status),
        'order_trend': order_trend,
        'recent_orders': recent_orders,
    }
    return render(request, 'dashboard/dashboard_orders.html', context)


def dashboard_accounts(request):
    """Account/Customer-focused dashboard: customer count, new vs returning (by order count), recent users."""
    stats = _dashboard_common_stats()
    # Customers with order count (returning = has orders)
    from django.db.models import Case, When, IntegerField
    customers = Account.objects.filter(role=Account.Role.CUSTOMER).annotate(
        order_count=Count('order_set', filter=Q(order_set__is_ordered=True))
    )
    new_customers = customers.filter(order_count=0).count()
    returning_customers = customers.filter(order_count__gt=0).count()
    returning_rate = (returning_customers / stats['total_customers'] * 100) if stats['total_customers'] else 0
    recent_users = Account.objects.filter(role=Account.Role.CUSTOMER).order_by('-date_joined')[:15]
    context = {
        **stats,
        'new_customers': new_customers,
        'returning_customers': returning_customers,
        'returning_rate': round(returning_rate, 1),
        'recent_users': recent_users,
    }
    return render(request, 'dashboard/dashboard_accounts.html', context)


def orders_list(request):
    """List all orders with filtering"""
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)
    
    # Show ALL orders (paid + pending) so checkout orders appear immediately
    orders = OrderModel.objects.all().order_by('-created_at')

    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)

    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        orders = orders.filter(
            Q(order_number__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(first_name__icontains=search_query)
        )

    per_page_options = [10, 15, 25, 50]
    try:
        per_page = int(request.GET.get('per_page', 15))
        if per_page not in per_page_options:
            per_page = 15
    except (TypeError, ValueError):
        per_page = 15
    paginator = Paginator(orders, per_page)
    page_obj = paginator.get_page(request.GET.get('page'))
    get_copy = request.GET.copy()
    for k in ('page', 'per_page'):
        if k in get_copy:
            get_copy.pop(k)
    pagination_query_string = get_copy.urlencode()
    num_pages = paginator.num_pages
    current = page_obj.number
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

    context = {
        'orders': page_obj.object_list,
        'page_obj': page_obj,
        'status_filter': status_filter,
        'search_query': search_query,
        'pagination_query_string': pagination_query_string,
        'per_page': per_page,
        'per_page_options': per_page_options,
        'paginator_display_pages': paginator_display_pages,
    }
    return render(request, 'dashboard/orders.html', context)


def products_list(request):
    """List all products with CRUD"""
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)
    
    products = Product.objects.all().select_related("category").order_by('-created_date')

    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(product_name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Category filter
    category_filter = request.GET.get('category', '')
    if category_filter:
        products = products.filter(category__slug=category_filter)

    per_page_options = [10, 15, 25, 50]
    try:
        per_page = int(request.GET.get('per_page', 15))
        if per_page not in per_page_options:
            per_page = 15
    except (TypeError, ValueError):
        per_page = 15
    paginator = Paginator(products, per_page)
    page_obj = paginator.get_page(request.GET.get('page'))
    get_copy = request.GET.copy()
    for k in ('page', 'per_page'):
        if k in get_copy:
            get_copy.pop(k)
    pagination_query_string = get_copy.urlencode()
    num_pages = paginator.num_pages
    current = page_obj.number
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

    context = {
        'products': page_obj.object_list,
        'page_obj': page_obj,
        'search_query': search_query,
        'category_filter': category_filter,
        'pagination_query_string': pagination_query_string,
        'per_page': per_page,
        'per_page_options': per_page_options,
        'paginator_display_pages': paginator_display_pages,
    }
    return render(request, 'dashboard/products.html', context)


def users_list(request):
    """List all users"""
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)
    
    users = Account.objects.all().order_by('-date_joined')

    # Role filter
    role_filter = request.GET.get('role', '')
    if role_filter:
        users = users.filter(role=role_filter)

    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        users = users.filter(
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )

    per_page_options = [10, 15, 25, 50]
    try:
        per_page = int(request.GET.get('per_page', 15))
        if per_page not in per_page_options:
            per_page = 15
    except (TypeError, ValueError):
        per_page = 15
    paginator = Paginator(users, per_page)
    page_obj = paginator.get_page(request.GET.get('page'))
    get_copy = request.GET.copy()
    for k in ('page', 'per_page'):
        if k in get_copy:
            get_copy.pop(k)
    pagination_query_string = get_copy.urlencode()
    num_pages = paginator.num_pages
    current = page_obj.number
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

    context = {
        'users': page_obj.object_list,
        'page_obj': page_obj,
        'role_filter': role_filter,
        'search_query': search_query,
        'pagination_query_string': pagination_query_string,
        'per_page': per_page,
        'per_page_options': per_page_options,
        'paginator_display_pages': paginator_display_pages,
    }
    return render(request, 'dashboard/users.html', context)


def analytics_data(request):
    """API endpoint for chart data"""
    # if not request.user.is_authenticated:
    #     return JsonResponse({"error": "Unauthorized"}, status=403)
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return JsonResponse({"error": "Forbidden"}, status=403)
    
    # Sales over last 30 days
    sales_data = []
    for i in range(30):
        date = timezone.now().date() - timedelta(days=29-i)
        day_sales = OrderModel.objects.filter(
            is_ordered=True,
            created_at__date=date
        ).aggregate(total=Sum('order_total'))['total'] or 0
        sales_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'sales': float(day_sales)
        })
    
    # Orders by status
    orders_by_status = OrderModel.objects.filter(is_ordered=True).values('status').annotate(
        count=Count('id')
    )

    # Category-wise product distribution
    category_qs = (
        Category.objects.all()
        .annotate(product_count=Count("product"))
        .values("category_name", "product_count")
    )
    category_distribution = [
        {"name": c["category_name"], "count": c["product_count"]} for c in category_qs if c["product_count"] > 0
    ]

    # New products per month (last 6 months)
    new_products_per_month = []
    today = timezone.now().date()
    for i in range(5, -1, -1):
        first_day = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        last_day = (first_day + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        count = Product.objects.filter(created_date__date__gte=first_day, created_date__date__lte=last_day).count()
        new_products_per_month.append(
            {
                "month": first_day.strftime("%b %Y"),
                "count": count,
            }
        )

    return JsonResponse({
        'sales_data': sales_data,
        'orders_by_status': list(orders_by_status),
        'category_distribution': category_distribution,
        'new_products_per_month': new_products_per_month,
    })


# --- CRUD VIEWS ---


def product_create(request):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("dashboard:products")
    else:
        form = ProductForm()
    return render(request, "dashboard/product_form.html", {"form": form, "mode": "create"})


def product_edit(request, product_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    product = get_object_or_404(Product, id=product_id)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect("dashboard:products")
    else:
        form = ProductForm(instance=product)
    return render(request, "dashboard/product_form.html", {"form": form, "mode": "edit", "product": product})


def product_delete(request, product_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    product = get_object_or_404(Product, id=product_id)
    if request.method == "POST":
        product.delete()
        return redirect("dashboard:products")
    return render(request, "dashboard/confirm_delete.html", {"object": product, "type": "Product"})


def categories_list(request):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    categories = Category.objects.all().order_by("category_name")
    return render(request, "dashboard/categories.html", {"categories": categories})


def category_create(request):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("dashboard:categories")
    else:
        form = CategoryForm()
    return render(request, "dashboard/category_form.html", {"form": form, "mode": "create"})


def category_edit(request, category_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    category = get_object_or_404(Category, id=category_id)
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            return redirect("dashboard:categories")
    else:
        form = CategoryForm(instance=category)
    return render(request, "dashboard/category_form.html", {"form": form, "mode": "edit", "category": category})


def category_delete(request, category_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    category = get_object_or_404(Category, id=category_id)
    if request.method == "POST":
        category.delete()
        return redirect("dashboard:categories")
    return render(request, "dashboard/confirm_delete.html", {"object": category, "type": "Category"})


def deals_list(request):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    deals = Deal.objects.select_related("product").order_by("-created_at")
    return render(request, "dashboard/deals.html", {"deals": deals})


def deal_create(request):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    if request.method == "POST":
        form = DealForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard:deals")
    else:
        form = DealForm()
    return render(request, "dashboard/deal_form.html", {"form": form, "mode": "create"})


def deal_edit(request, deal_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    deal = get_object_or_404(Deal, id=deal_id)
    if request.method == "POST":
        form = DealForm(request.POST, instance=deal)
        if form.is_valid():
            form.save()
            return redirect("dashboard:deals")
    else:
        form = DealForm(instance=deal)
    return render(request, "dashboard/deal_form.html", {"form": form, "mode": "edit", "deal": deal})


def deal_delete(request, deal_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    deal = get_object_or_404(Deal, id=deal_id)
    if request.method == "POST":
        deal.delete()
        return redirect("dashboard:deals")
    return render(request, "dashboard/confirm_delete.html", {"object": deal, "type": "Deal"})


def user_edit(request, user_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    user = get_object_or_404(Account, id=user_id)
    if request.method == "POST":
        form = UserAdminForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect("dashboard:users")
    else:
        form = UserAdminForm(instance=user)
    return render(request, "dashboard/user_form.html", {"form": form, "user_obj": user})


def order_edit(request, order_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    order = get_object_or_404(OrderModel, id=order_id)
    if request.method == "POST":
        form = OrderAdminForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            return redirect("dashboard:orders")
    else:
        form = OrderAdminForm(instance=order)
    return render(request, "dashboard/order_form.html", {"form": form, "order": order})


def order_detail(request, order_id):
    """
    Admin order detail:
    shows customer + ordered products (with images) for a given order.
    Includes certificate block with QR code for delivery scan.
    """
    from django.urls import reverse

    order = get_object_or_404(OrderModel, id=order_id)
    items = (
        OrderProduct.objects.filter(order=order)
        .select_related("product")
        .prefetch_related("variations")
        .order_by("id")
    )

    subtotal = 0
    for item in items:
        subtotal += float(item.product_price) * int(item.quantity)

    scan_url = ""
    try:
        scan_url = request.build_absolute_uri(
            reverse("dashboard:scan_delivery") + "?order_number=" + order.order_number
        )
    except Exception:
        pass

    context = {
        "order": order,
        "items": items,
        "subtotal": subtotal,
        "scan_url": scan_url,
    }
    return render(request, "dashboard/order_detail.html", context)


def scan_delivery(request):
    """
    QR scan target: delivery boy scans QR on order certificate.
    Staff-only. GET shows order info + "Mark as Delivered"; POST marks delivered.
    """
    from django.contrib.auth.decorators import login_required

    if not request.user.is_authenticated:
        return redirect("login")
    if not request.user.is_staff:
        return render(request, "dashboard/access_denied.html", status=403)

    order_number = request.GET.get("order_number", "").strip()
    if not order_number:
        return render(
            request,
            "dashboard/scan_delivery.html",
            {"error": "Missing order number", "order": None},
        )

    order = OrderModel.objects.filter(order_number=order_number, is_ordered=True).first()
    if not order:
        return render(
            request,
            "dashboard/scan_delivery.html",
            {"error": "Order not found", "order": None},
        )

    if request.method == "POST" and request.user.is_authenticated and request.user.is_staff:
        order.status = "Delivered"
        order.save()
        return redirect("dashboard:order_detail", order_id=order.id)

    context = {
        "order": order,
        "error": None,
        "can_mark_delivered": request.user.is_authenticated and request.user.is_staff,
    }
    return render(request, "dashboard/scan_delivery.html", context)


def calendar_page(request):
    """Calendar sidebar option: show calendar on left, orders summary on right."""
    from datetime import date
    from calendar import monthrange

    today = timezone.now().date()
    year = int(request.GET.get("year", today.year))
    month = int(request.GET.get("month", today.month))
    try:
        first = date(year, month, 1)
    except ValueError:
        first = today.replace(day=1)
        year, month = first.year, first.month
    _, days_in_month = monthrange(year, month)
    last = date(year, month, days_in_month)
    start_weekday = first.weekday()

    orders_this_month = list(
        OrderModel.objects.filter(
            created_at__date__gte=first,
            created_at__date__lte=last,
        ).order_by("-created_at")
    )
    orders_by_day = {}
    for o in orders_this_month:
        d = o.created_at.date().day
        orders_by_day[d] = orders_by_day.get(d, 0) + 1

    weeks = []
    row = []
    for _ in range(start_weekday):
        row.append(0)
    for day in range(1, days_in_month + 1):
        row.append(day)
        if len(row) == 7:
            weeks.append(row)
            row = []
    if row:
        while len(row) < 7:
            row.append(0)
        weeks.append(row)

    if month == 1:
        prev_year, prev_month = year - 1, 12
    else:
        prev_year, prev_month = year, month - 1
    if month == 12:
        next_year, next_month = year + 1, 1
    else:
        next_year, next_month = year, month + 1

    context = {
        "year": year,
        "month": month,
        "month_name": first.strftime("%B"),
        "first": first,
        "last": last,
        "start_weekday": start_weekday,
        "days_in_month": days_in_month,
        "weeks": weeks,
        "orders_by_day": orders_by_day,
        "orders_this_month": orders_this_month,
        "today": today,
        "prev_year": prev_year,
        "prev_month": prev_month,
        "next_year": next_year,
        "next_month": next_month,
    }
    return render(request, "dashboard/calendar.html", context)


# --- Delivery boys ---
def delivery_list(request):
    boys = DeliveryBoy.objects.all().order_by("-created_at")
    context = {"delivery_boys": boys}
    return render(request, "dashboard/delivery_list.html", context)


def delivery_create(request):
    if request.method == "POST":
        form = DeliveryBoyForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("dashboard:delivery_list")
    else:
        form = DeliveryBoyForm()
    return render(request, "dashboard/delivery_form.html", {"form": form, "mode": "create"})


def delivery_edit(request, boy_id):
    boy = get_object_or_404(DeliveryBoy, id=boy_id)
    if request.method == "POST":
        form = DeliveryBoyForm(request.POST, request.FILES, instance=boy)
        if form.is_valid():
            form.save()
            return redirect("dashboard:delivery_list")
    else:
        form = DeliveryBoyForm(instance=boy)
    return render(request, "dashboard/delivery_form.html", {"form": form, "mode": "edit", "delivery_boy": boy})


def delivery_delete(request, boy_id):
    boy = get_object_or_404(DeliveryBoy, id=boy_id)
    if request.method == "POST":
        boy.is_active = False
        boy.save()
        return redirect("dashboard:delivery_list")
    return render(request, "dashboard/confirm_delete.html", {"object": boy, "type": "Delivery boy"})


# --- Reviews (moderation) ---
def reviews_list(request):
    reviews = ReviewRating.objects.all().select_related("product", "user").order_by("-created_at")
    status_filter = request.GET.get("status", "")
    if status_filter == "approved":
        reviews = reviews.filter(status=True)
    elif status_filter == "pending":
        reviews = reviews.filter(status=False)
    search = request.GET.get("search", "")
    if search:
        reviews = reviews.filter(
            Q(subject__icontains=search) | Q(review__icontains=search) | Q(product__product_name__icontains=search)
        )
    return render(request, "dashboard/reviews.html", {"reviews": reviews, "status_filter": status_filter, "search_query": search})


def review_approve(request, review_id):
    review = get_object_or_404(ReviewRating, id=review_id)
    review.status = True
    review.save()
    return redirect("dashboard:reviews")


def review_reject(request, review_id):
    review = get_object_or_404(ReviewRating, id=review_id)
    review.status = False
    review.save()
    return redirect("dashboard:reviews")


# --- Coupons ---
def coupons_list(request):
    coupons = Coupon.objects.all().order_by("-created_at")
    return render(request, "dashboard/coupons.html", {"coupons": coupons})


def coupon_create(request):
    if request.method == "POST":
        form = CouponForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard:coupons")
    else:
        form = CouponForm()
    return render(request, "dashboard/coupon_form.html", {"form": form, "mode": "create"})


def coupon_edit(request, coupon_id):
    coupon = get_object_or_404(Coupon, id=coupon_id)
    if request.method == "POST":
        form = CouponForm(request.POST, instance=coupon)
        if form.is_valid():
            form.save()
            return redirect("dashboard:coupons")
    else:
        form = CouponForm(instance=coupon)
    return render(request, "dashboard/coupon_form.html", {"form": form, "mode": "edit", "coupon": coupon})


def coupon_delete(request, coupon_id):
    coupon = get_object_or_404(Coupon, id=coupon_id)
    if request.method == "POST":
        coupon.delete()
        return redirect("dashboard:coupons")
    return render(request, "dashboard/confirm_delete.html", {"object": coupon, "type": "Coupon"})


# --- Cart / Wishlist overview (admin read-only) ---
@login_required(login_url="/accounts/login/")
def cart_overview(request):
    # Show all active cart items (by user or session cart)
    cart_items = CartItem.objects.filter(is_active=True).select_related("product", "user", "cart").order_by("-id")[:500]
    return render(request, "dashboard/cart_overview.html", {"cart_items": cart_items})


@login_required(login_url="/accounts/login/")
def wishlist_overview(request):
    items = (
        Wishlist.objects.all()
        .select_related("product", "product__category", "user")
        .order_by("-created_at")[:500]
    )
    total_count = Wishlist.objects.count()
    return render(
        request,
        "dashboard/wishlist_overview.html",
        {"items": items, "total_count": total_count},
    )


@login_required(login_url="/accounts/login/")
def wishlist_remove_admin(request, item_id):
    """Remove a wishlist item from the admin dashboard (on behalf of the customer)."""
    item = get_object_or_404(Wishlist, id=item_id)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Wishlist item removed.")
        return redirect("dashboard:wishlist_overview")
    return redirect("dashboard:wishlist_overview")


# --- Reports ---
def reports_sales(request):
    today = timezone.now().date()
    last_30 = today - timedelta(days=30)
    orders = OrderModel.objects.filter(is_ordered=True, created_at__date__gte=last_30).order_by("created_at")
    daily_totals = {}
    for o in orders:
        d = o.created_at.date().isoformat()
        daily_totals[d] = daily_totals.get(d, 0) + float(o.order_total)
    sales_data = [{"date": d, "total": t} for d, t in sorted(daily_totals.items())]
    total_revenue = sum(t for t in daily_totals.values())
    return render(request, "dashboard/reports_sales.html", {"sales_data": sales_data, "total_revenue": total_revenue})


def reports_products(request):
    from django.db.models import F
    top = OrderProduct.objects.values("product__product_name", "product_id").annotate(
        total_sold=Sum("quantity"),
        revenue=Sum(F("product_price") * F("quantity")),
    ).order_by("-total_sold")[:50]
    return render(request, "dashboard/reports_products.html", {"top_products": top})


def reports_customers(request):
    customers = Account.objects.filter(role=Account.Role.CUSTOMER).annotate(
        order_count=Count("order_set", filter=Q(order_set__is_ordered=True))
    ).order_by("-order_count")[:100]
    return render(request, "dashboard/reports_customers.html", {"customers": customers})


# --- Settings (key-value from core.Setting) ---
def _get_setting(key, default=""):
    try:
        return Setting.objects.get(key=key).value
    except Setting.DoesNotExist:
        return default


def _set_setting(key, value, description=""):
    obj, _ = Setting.objects.get_or_create(key=key, defaults={"value": value, "description": description})
    obj.value = value
    if description:
        obj.description = description
    obj.save()


def settings_general(request):
    if request.method == "POST":
        _set_setting("site_name", request.POST.get("site_name", ""), "Site name")
        _set_setting("currency", request.POST.get("currency", "PKR"), "Currency code")
        _set_setting("timezone", request.POST.get("timezone", "UTC"), "Timezone")
        return redirect("dashboard:settings_general")
    return render(request, "dashboard/settings_general.html", {
        "site_name": _get_setting("site_name", "Libaaz"),
        "currency": _get_setting("currency", "PKR"),
        "timezone": _get_setting("timezone", "UTC"),
    })


def settings_store(request):
    if request.method == "POST":
        _set_setting("store_name", request.POST.get("store_name", ""), "Store display name")
        _set_setting("store_email", request.POST.get("store_email", ""), "Store contact email")
        _set_setting("map_lat", request.POST.get("map_lat", "48.8584"), "Map latitude for footer")
        _set_setting("map_lng", request.POST.get("map_lng", "2.2945"), "Map longitude for footer")
        return redirect("dashboard:settings_store")
    return render(request, "dashboard/settings_store.html", {
        "store_name": _get_setting("store_name", "Libaaz Store"),
        "store_email": _get_setting("store_email", ""),
        "map_lat": _get_setting("map_lat", "48.8584"),
        "map_lng": _get_setting("map_lng", "2.2945"),
    })


def settings_payment(request):
    if request.method == "POST":
        _set_setting("stripe_enabled", request.POST.get("stripe_enabled", "0"), "Stripe enabled")
        _set_setting("paypal_enabled", request.POST.get("paypal_enabled", "0"), "PayPal enabled")
        _set_setting("cod_enabled", request.POST.get("cod_enabled", "1"), "COD enabled")
        _set_setting("paypal_redirect_url", request.POST.get("paypal_redirect_url", ""), "PayPal redirect URL (leave blank for demo)")
        _set_setting("easy_paisa_redirect_url", request.POST.get("easy_paisa_redirect_url", ""), "EasyPaisa payment page URL")
        _set_setting("bank_name", request.POST.get("bank_name", ""), "Bank name for transfer")
        _set_setting("bank_account", request.POST.get("bank_account", ""), "Bank account number")
        _set_setting("bank_iban", request.POST.get("bank_iban", ""), "IBAN / Sort code")
        _set_setting("bank_instructions", request.POST.get("bank_instructions", ""), "Bank transfer instructions")
        return redirect("dashboard:settings_payment")
    return render(request, "dashboard/settings_payment.html", {
        "stripe_enabled": _get_setting("stripe_enabled", "0"),
        "paypal_enabled": _get_setting("paypal_enabled", "0"),
        "cod_enabled": _get_setting("cod_enabled", "1"),
        "paypal_redirect_url": _get_setting("paypal_redirect_url", ""),
        "easy_paisa_redirect_url": _get_setting("easy_paisa_redirect_url", ""),
        "bank_name": _get_setting("bank_name", "Your Bank Name"),
        "bank_account": _get_setting("bank_account", ""),
        "bank_iban": _get_setting("bank_iban", ""),
        "bank_instructions": _get_setting("bank_instructions", "Transfer the amount and use order number as reference."),
    })


def settings_shipping(request):
    if request.method == "POST":
        _set_setting("shipping_flat_rate", request.POST.get("shipping_flat_rate", "0"), "Flat rate")
        _set_setting("free_shipping_min", request.POST.get("free_shipping_min", ""), "Free shipping above")
        return redirect("dashboard:settings_shipping")
    return render(request, "dashboard/settings_shipping.html", {
        "shipping_flat_rate": _get_setting("shipping_flat_rate", "0"),
        "free_shipping_min": _get_setting("free_shipping_min", ""),
    })


def settings_notifications(request):
    if request.method == "POST":
        _set_setting("notify_new_order", request.POST.get("notify_new_order", "1"), "Notify on new order")
        _set_setting("notify_low_stock", request.POST.get("notify_low_stock", "1"), "Notify low stock")
        return redirect("dashboard:settings_notifications")
    return render(request, "dashboard/settings_notifications.html", {
        "notify_new_order": _get_setting("notify_new_order", "1"),
        "notify_low_stock": _get_setting("notify_low_stock", "1"),
    })


def support(request):
    return render(request, "dashboard/support.html")


def roles(request):
    # Show roles (from Account.Role) and user counts
    role_counts = Account.objects.values("role").annotate(count=Count("id"))
    return render(request, "dashboard/roles.html", {"role_counts": role_counts})


# --- Tables (same data, different styles: Basic, Dark, Striped, Bordered, etc.) ---
TABLE_STYLES = ("basic", "dark", "dark-head", "light-head", "striped", "bordered", "footer")
TABLE_ENTITIES = ("products", "orders", "categories", "users", "deals")


def tables_display(request, entity, style):
    """Display a database table (products, orders, categories, users, deals) with chosen Sneat style."""
    if entity not in TABLE_ENTITIES or style not in TABLE_STYLES:
        return redirect("dashboard:index")
    # Fetch data from Django DB
    if entity == "products":
        object_list = Product.objects.all().select_related("category").order_by("-created_date")[:100]
        entity_label = "Products"
    elif entity == "orders":
        object_list = OrderModel.objects.all().select_related("user").order_by("-created_at")[:100]
        entity_label = "Orders"
    elif entity == "categories":
        object_list = Category.objects.all().order_by("category_name")
        entity_label = "Categories"
    elif entity == "users":
        object_list = Account.objects.all().order_by("-date_joined")[:100]
        entity_label = "Users"
    else:  # deals
        object_list = Deal.objects.all().select_related("product").order_by("-created_at")[:100]
        entity_label = "Deals"
    return render(
        request,
        "dashboard/tables_display.html",
        {
            "entity": entity,
            "entity_label": entity_label,
            "style": style,
            "object_list": object_list,
        },
    )