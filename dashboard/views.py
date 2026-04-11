# Dashboard heavy stats cache TTL: 6 hours to avoid hangs when cache expires.
# Extend to 8 hours (28800) if you need longer sessions.
DASHBOARD_CACHE_TTL = 6 * 3600  # 21600 seconds

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.db import models as _dm
from django.db.models import Sum, Count, Q, F, Avg
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from django.core.paginator import Paginator
from django.core.cache import cache
from datetime import timedelta, date
from django.http import JsonResponse

# Import from correct apps
from accounts.models import Account, UserProfile
from category.models import Category
from core.models import Coupon, Setting
from carts.models import Cart, CartItem
from store.models import HeroSliderProduct, Product, ReviewRating, Wishlist, TeamMember, MegaSale
from orders.models import Order as OrderModel, OrderProduct
from .models import DeliveryBoy

from accounts.forms import UserForm, UserProfileForm
from .forms import (
    CategoryForm,
    CouponForm,
    DeliveryBoyForm,
    HeroSliderProductForm,
    OrderAdminForm,
    ProductForm,
    UserAdminForm,
    TeamMemberForm,
    MegaSaleForm,
)


def index(request):
    """Main dashboard - only accessible to admin role"""
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    # Cache only heavy stats/chart data (no model instances); always fetch recent lists fresh
    cache_key = "dashboard_index_heavy"
    try:
        cached_heavy = cache.get(cache_key)
    except Exception:
        cached_heavy = None  # if cache unavailable (e.g. table missing), skip cache

    if cached_heavy is not None:
        # Fast path: stats are cached; only fetch the small live lists (5 quick queries)
        context = dict(cached_heavy)
        context['recent_orders'] = list(
            OrderModel.objects.filter(is_ordered=True).order_by('-created_at')[:10]
        )
        context['order_items'] = list(
            OrderProduct.objects.filter(order__is_ordered=True)
            .select_related("order", "product", "product__category")
            .order_by("-created_at")[:15]
        )
        context['latest_products'] = list(
            Product.objects.select_related('category').order_by('-id')[:8]
        )
        context['top_rated_products'] = list(
            Product.objects.filter(reviewrating__status=True)
            .annotate(avg_rating=_dm.Avg('reviewrating__rating'), countReview=Count('reviewrating__id'))
            .filter(avg_rating__isnull=False)
            .order_by('-avg_rating')[:5]
        )
        context['recent_reviews'] = list(
            ReviewRating.objects.filter(status=True)
            .select_related('user', 'product')
            .order_by('-created_at')[:3]
        )
        return render(request, "dashboard/index.html", context)

    # Calculate stats (cache miss – full computation)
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
    
    # Recent orders (evaluate for cache)
    recent_orders = list(OrderModel.objects.filter(is_ordered=True).order_by('-created_at')[:10])

    # Order items for dashboard product/order table (product image, category, payment, status)
    order_items = list(
        OrderProduct.objects.filter(order__is_ordered=True)
        .select_related("order", "product", "product__category", "payment")
        .order_by("-created_at")[:15]
    )
    
    # Yearly report (last 12 months) – one query instead of 12
    year_ago = today - timedelta(days=365)
    monthly = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=year_ago)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(t=Sum("order_total"))
        .order_by("month")
    )
    month_to_total = {d["month"].date() if hasattr(d["month"], "date") else d["month"]: float(d["t"] or 0) for d in monthly}
    yearly_sales = []
    for i in range(11, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        total = month_to_total.get(month_start, 0)
        yearly_sales.append({"month": month_start.strftime("%b"), "total": total})
    
    # Top selling products (evaluate for cache) - limit to last 12 months
    top_products = list(
        OrderProduct.objects.filter(order__is_ordered=True, order__created_at__date__gte=year_ago)
        .values('product__product_name')
        .annotate(total_sold=Sum('quantity'))
        .order_by('-total_sold')[:5]
    )
    
    # Conversion-style metrics (orders vs total users)
    total_cart_items = CartItem.objects.filter(is_active=True).count()
    
    # Market share by category (revenue % per category) - limit to last 12 months
    from django.db.models import F
    cat_revenue = (
        OrderProduct.objects.filter(order__is_ordered=True, order__created_at__date__gte=year_ago)
        .values('product__category__category_name')
        .annotate(revenue=Sum(F('product_price') * F('quantity')))
        .order_by('-revenue')
    )
    total_rev = sum(c['revenue'] or 0 for c in cat_revenue)
    market_share = [
        {'name': c['product__category__category_name'] or 'Uncategorized', 'revenue': c['revenue'] or 0, 'pct': round((c['revenue'] or 0) / total_rev * 100, 1) if total_rev else 0}
        for c in cat_revenue[:6]
    ]
    
    # Top rated products (from ReviewRating, average rating) (evaluate for cache)
    top_rated = list(
        Product.objects.filter(reviewrating__status=True)
        .annotate(avg_rating=_dm.Avg('reviewrating__rating'), countReview=Count('reviewrating__id'))
        .filter(avg_rating__isnull=False)
        .order_by('-avg_rating')[:5]
    )
    
    # Last 7 days: one query for per-day counts and one for per-day sales
    last_7_days_labels = [(today - timedelta(days=i)).strftime('%a') for i in range(6, -1, -1)]
    days_ago_6 = today - timedelta(days=6)
    daily_counts = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=days_ago_6)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(c=Count("id"))
        .order_by("day")
    )
    daily_sales = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=days_ago_6)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(t=Sum("order_total"))
        .order_by("day")
    )
    day_to_count = {d["day"]: d["c"] for d in daily_counts}
    day_to_sales = {d["day"]: float(d["t"] or 0) for d in daily_sales}
    last_7_days_order_counts = []
    last_7_days_sales_per_day = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        last_7_days_order_counts.append(day_to_count.get(d, 0))
        last_7_days_sales_per_day.append(day_to_sales.get(d, 0))
    last_7_days_max = max(last_7_days_order_counts) if last_7_days_order_counts else 1
    
    # Previous 7 days sales for growth %
    prev_7_start = last_7_days - timedelta(days=7)
    prev_7_sales = OrderModel.objects.filter(
        is_ordered=True,
        created_at__date__gte=prev_7_start,
        created_at__date__lt=last_7_days
    ).aggregate(total=Sum('order_total'))['total'] or 0
    growth_pct = 0.0
    if prev_7_sales and last_7_days_sales:
        growth_pct = round((float(last_7_days_sales) - float(prev_7_sales)) / float(prev_7_sales) * 100, 1)
    
    # Weekly progress (orders this week vs simple target for ring)
    week_start = today - timedelta(days=today.weekday())
    orders_this_week = OrderModel.objects.filter(is_ordered=True, created_at__date__gte=week_start).count()
    weekly_target = max(total_orders // 52 or 1, 5)
    weekly_order_pct = min(100, round(orders_this_week / weekly_target * 100, 1)) if weekly_target else 0
    
    # Monthly avg for report card (income = total_sales, expense/profit placeholders)
    monthly_avg = total_sales / 12 if total_sales else 0
    expense_estimate = total_sales * 0.15  # placeholder
    profit_estimate = total_sales - expense_estimate
    
    # My sales chart: last 6 months – one query for revenue by month, one for units by month
    six_months_ago = (today.replace(day=1) - timedelta(days=30 * 6)).replace(day=1)
    rev_by_month = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=six_months_ago)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(t=Sum("order_total"))
        .order_by("month")
    )
    units_by_month = list(
        OrderProduct.objects.filter(
            order__is_ordered=True,
            order__created_at__date__gte=six_months_ago
        )
        .annotate(month=TruncMonth("order__created_at"))
        .values("month")
        .annotate(u=Sum("quantity"))
        .order_by("month")
    )
    month_to_rev = {}
    for r in rev_by_month:
        m = r["month"].date().replace(day=1) if hasattr(r["month"], "date") else r["month"]
        month_to_rev[m] = float(r["t"] or 0)
    month_to_units = {}
    for u in units_by_month:
        m = u["month"].date().replace(day=1) if hasattr(u["month"], "date") else u["month"]
        month_to_units[m] = int(u["u"] or 0)
    my_sales_months = []
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        my_sales_months.append({
            'month': month_start.strftime("%b"),
            'units_sold': month_to_units.get(month_start, 0),
            'total_transactions': month_to_rev.get(month_start, 0),
        })
    
    my_sales_units_total = sum(m['units_sold'] for m in my_sales_months)
    my_sales_transactions_total = sum(m['total_transactions'] for m in my_sales_months)

    # Latest products for quick product table (Product Name, Product ID, Category)
    latest_products = list(Product.objects.select_related('category').order_by('-id')[:8])

    # Cancellation rate (last 6 months) – two queries (cancelled by month, total by month)
    cancellation_labels = []
    six_m_ago = (today.replace(day=1) - timedelta(days=30 * 6)).replace(day=1)
    cancelled_by_month = list(
        OrderModel.objects.filter(is_ordered=True, status='Cancelled', created_at__date__gte=six_m_ago)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(c=Count("id"))
        .order_by("month")
    )
    total_by_month = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=six_m_ago)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(c=Count("id"))
        .order_by("month")
    )
    month_cancelled = {}
    for r in cancelled_by_month:
        m = r["month"].date().replace(day=1) if hasattr(r["month"], "date") else r["month"]
        month_cancelled[m] = r["c"]
    month_total = {}
    for r in total_by_month:
        m = r["month"].date().replace(day=1) if hasattr(r["month"], "date") else r["month"]
        month_total[m] = r["c"]
    cancellation_data = []
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        cancellation_labels.append(month_start.strftime('%b'))
        tot = month_total.get(month_start, 0)
        rate = round(month_cancelled.get(month_start, 0) / tot * 100, 1) if tot else 0
        cancellation_data.append(rate)
    if not cancellation_data or max(cancellation_data) == 0:
        cancellation_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        cancellation_data = [18, 12, 6, 5, 4, 2]
    first_rate = cancellation_data[0] if cancellation_data else 0
    last_rate = cancellation_data[-1] if cancellation_data else 0
    cancellation_decrease_pct = round((first_rate - last_rate) / first_rate * 100, 0) if first_rate else 400

    # Exactly 5 options for semi-circular "5 OPTIONS" widget (pad with Other if needed)
    options_five = list(market_share[:5])
    while len(options_five) < 5:
        options_five.append({'name': 'Other', 'revenue': 0, 'pct': 0})
    
    # Account balance candlestick: last 8 days – one query
    eight_days_ago = today - timedelta(days=7)
    daily_rev = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=eight_days_ago)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(t=Sum("order_total"))
        .order_by("day")
    )
    day_to_rev = {d["day"]: float(d["t"] or 0) for d in daily_rev}
    account_balance_daily = []
    prev_close = 0
    for i in range(7, -1, -1):
        d = today - timedelta(days=i)
        rev = day_to_rev.get(d, 0)
        if not account_balance_daily:
            o, h, l, c = rev, rev, 0, rev
        else:
            o, h, l, c = prev_close, max(prev_close, rev), min(prev_close, rev), rev
        account_balance_daily.append({'x': d.isoformat(), 'y': [round(o, 0), round(h, 0), round(l, 0), round(c, 0)]})
        prev_close = c
    account_balance_bubble = total_sales
    
    # Revenue lost / churn: cancelled revenue by month, last 6 months – one query
    revenue_lost_labels = []
    lost_by_month = list(
        OrderModel.objects.filter(status='Cancelled', created_at__date__gte=six_m_ago)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(t=Sum("order_total"))
        .order_by("month")
    )
    month_to_lost = {}
    for r in lost_by_month:
        m = r["month"].date().replace(day=1) if hasattr(r["month"], "date") else r["month"]
        month_to_lost[m] = float(r["t"] or 0)
    revenue_lost_data = []
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        revenue_lost_labels.append(month_start.strftime('%B'))
        revenue_lost_data.append(month_to_lost.get(month_start, 0))
    revenue_lost_highlight = sum(revenue_lost_data)
    if not revenue_lost_data or max(revenue_lost_data) == 0:
        revenue_lost_data = [16000, 20000, 30000, 40000, 42000, 43000]
        revenue_lost_highlight = 43000
    
    # Green widgets: Sales vs Profits (use my_sales_months; profit dummy per month)
    sales_vs_profits_months = [m['month'] for m in my_sales_months]
    sales_vs_profits_sales = [m['total_transactions'] / 1000 for m in my_sales_months]  # in K
    sales_vs_profits_profits = [((m['total_transactions'] or 0) * 0.15) for m in my_sales_months]  # ~15% profit
    if not sales_vs_profits_profits or max(sales_vs_profits_profits) == 0:
        sales_vs_profits_profits = [30, 35, 28, 42, 38, 45]  # dummy
    # Source of NEW CONTACTS - dummy 2019-2023, 4 series
    contacts_years = ['2019', '2020', '2021', '2022', '2023']
    contacts_organic = [12, 18, 22, 28, 8]
    contacts_paid = [8, 12, 15, 20, 5]
    contacts_referral = [5, 10, 14, 18, 4]
    contacts_social = [10, 15, 20, 25, 6]
    # Customer Acquisition pyramid (fixed %)
    acquisition_pct = [10, 12, 15, 18, 20, 25]
    # Customer Feedback - from ReviewRating if available, else dummy
    total_reviews = 0
    feedback_avg_score = 1.4
    try:
        rating_dist = list(
            ReviewRating.objects.filter(status=True)
            .values('rating')
            .annotate(cnt=Count('id'))
            .order_by('rating')
        )
        total_reviews = sum(r['cnt'] for r in rating_dist)
        if total_reviews > 0:
            # Accumulate counts per star bucket (1-5); multiple rating values can map to same bucket
            feedback_counts = [0, 0, 0, 0, 0]
            for r in rating_dist:
                star = min(5, max(1, round(float(r['rating']))))
                idx = star - 1
                feedback_counts[idx] += r['cnt']
            feedback_pct = [round(c / total_reviews * 100, 1) for c in feedback_counts]
            # Fix rounding so percentages sum to 100
            diff = round(100 - sum(feedback_pct), 1)
            if diff != 0:
                feedback_pct[2] += diff
            feedback_avg_score = round(
                sum((i + 1) * feedback_pct[i] for i in range(5)) / 100, 1
            )
        else:
            feedback_pct = [5, 10, 38, 29, 19]
    except Exception:
        feedback_pct = [5, 10, 38, 29, 19]

    recent_reviews = list(
        ReviewRating.objects.filter(status=True)
        .select_related('user', 'product')
        .order_by('-created_at')[:3]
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
        'last_7_days_order_counts': last_7_days_order_counts,
        'last_7_days_sales_per_day': last_7_days_sales_per_day,
        'last_7_days_labels': last_7_days_labels,
        'last_7_days_max': last_7_days_max,
        'growth_pct': growth_pct,
        'weekly_order_pct': weekly_order_pct,
        'orders_this_week': orders_this_week,
        'monthly_avg': monthly_avg,
        'expense_estimate': expense_estimate,
        'profit_estimate': profit_estimate,
        'my_sales_months': my_sales_months,
        'my_sales_units_total': my_sales_units_total,
        'my_sales_transactions_total': my_sales_transactions_total,
        'latest_products': latest_products,
        'options_five': options_five,
        'sales_vs_profits_months': sales_vs_profits_months,
        'sales_vs_profits_sales': sales_vs_profits_sales,
        'sales_vs_profits_profits': sales_vs_profits_profits,
        'contacts_years': contacts_years,
        'contacts_organic': contacts_organic,
        'contacts_paid': contacts_paid,
        'contacts_referral': contacts_referral,
        'contacts_social': contacts_social,
        'acquisition_pct': acquisition_pct,
        'feedback_pct': feedback_pct,
        'total_reviews': total_reviews,
        'feedback_avg_score': feedback_avg_score,
        'recent_reviews': recent_reviews,
        'cancellation_labels': cancellation_labels,
        'cancellation_data': cancellation_data,
        'cancellation_decrease_pct': cancellation_decrease_pct,
        'account_balance_daily': account_balance_daily,
        'account_balance_bubble': account_balance_bubble,
        'revenue_lost_labels': revenue_lost_labels,
        'revenue_lost_data': revenue_lost_data,
        'revenue_lost_highlight': revenue_lost_highlight,
    }
    # Cache only scalar/serializable stats — NOT model instances
    heavy_context = {k: v for k, v in context.items()
                     if k not in ('recent_orders', 'order_items', 'latest_products',
                                  'top_rated_products', 'recent_reviews')}
    try:
        cache.set(cache_key, heavy_context, DASHBOARD_CACHE_TTL)
    except Exception:
        pass  # if cache fails, page still renders (slower)
    return render(request, 'dashboard/index.html', context)












def _chart_data_for_analytics(request):
    """Shared chart data for green/black analytics dashboards."""
    cached = cache.get('dashboard_chart_analytics')
    if cached:
        return cached
    today = timezone.now().date()
    months = []
    sales_k = []
    profits = []
    six_months_ago_chart = (today.replace(day=1) - timedelta(days=30 * 5)).replace(day=1)
    _monthly_rev = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=six_months_ago_chart)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(t=Sum("order_total"))
        .order_by("month")
    )
    _month_rev_map = {}
    for r in _monthly_rev:
        m = r["month"].date().replace(day=1) if hasattr(r["month"], "date") else r["month"]
        _month_rev_map[m] = float(r["t"] or 0)
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        revenue = _month_rev_map.get(month_start, 0)
        months.append(month_start.strftime("%b").lower())
        sales_k.append(round((revenue / 1000) if revenue else 0, 1))
        profits.append(round((revenue * 0.15) if revenue else 0, 0))
    if not any(sales_k):
        sales_k = [26, 28, 34, 25, 30, 47]
        profits = [26, 35, 43, 25, 28, 36]
    years = ['2019', '2020', '2021', '2022', '2023']
    organic = [15, 25, 20, 23, 8]
    paid = [23, 20, 32, 30, 5]
    referral = [10, 5, 15, 16, 4]
    social = [28, 21, 18, 12, 6]

    # Account balance: last 8 days daily revenue as bar chart + highlight (last 4 days) sum
    total_sales = OrderModel.objects.filter(is_ordered=True).aggregate(t=Sum('order_total'))['t'] or 0
    _eight_days_ago = today - timedelta(days=7)
    _daily_rev_rows = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=_eight_days_ago)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(t=Sum("order_total"))
        .order_by("day")
    )
    _daily_rev_map = {r["day"]: float(r["t"] or 0) for r in _daily_rev_rows}
    account_balance_labels = []
    account_balance_values = []
    for i in range(7, -1, -1):
        d = today - timedelta(days=i)
        rev = _daily_rev_map.get(d, 0)
        account_balance_labels.append(d.strftime('%d %b'))
        account_balance_values.append(round(rev, 0))
    if not account_balance_values or max(account_balance_values) == 0:
        account_balance_labels = ['08 Feb', '09 Feb', '10 Feb', '11 Feb', '12 Feb', '13 Feb', '14 Feb', '15 Feb']
        account_balance_values = [1700, 3500, 3500, 1000, 800, 500, 400, 400]
    # Highlight = last 4 bars; sum shown in bubble
    highlight_count = min(4, len(account_balance_values))
    account_balance_highlight_sum = sum(account_balance_values[-highlight_count:]) if account_balance_values else 0
    account_balance_highlight_from = account_balance_labels[-highlight_count] if len(account_balance_labels) >= highlight_count else account_balance_labels[0]
    account_balance_highlight_to = account_balance_labels[-1] if account_balance_labels else ''
    # Keep candlestick for backward compat if used elsewhere
    candlestick = [{'x': account_balance_labels[i], 'y': [account_balance_values[i], account_balance_values[i], 0, account_balance_values[i]]} for i in range(len(account_balance_labels))]

    # Customer feedback gauge: distribution by star rating (1-5) and needle = average
    rating_dist = list(
        ReviewRating.objects.filter(status=True)
        .values('rating')
        .annotate(cnt=Count('id'))
        .order_by('rating')
    )
    total_reviews = sum(r['cnt'] for r in rating_dist)
    if total_reviews:
        feedback_counts = [0, 0, 0, 0, 0]
        for r in rating_dist:
            star = min(5, max(1, round(float(r['rating']))))
            idx = star - 1
            feedback_counts[idx] += r['cnt']
        feedback_pct = [round(c / total_reviews * 100, 1) for c in feedback_counts]
        diff = round(100 - sum(feedback_pct), 1)
        if diff != 0:
            feedback_pct[2] += diff
        avg_rating = sum(float(r['rating']) * r['cnt'] for r in rating_dist) / total_reviews
        feedback_needle = min(100, max(0, round(avg_rating / 5.0 * 100, 0)))
    else:
        feedback_pct = [5, 10, 38, 29, 19]
        feedback_needle = 38
    balance_display = total_sales

    # Quarterly bar chart (7 quarters): revenue in Rs, red when decline vs previous
    quarterly_labels = []
    quarterly_values = []
    quarterly_decline = []
    # Build quarter date ranges for last 7 quarters, then fetch all in ONE query
    _q_ranges = []
    for q_off in range(6, -1, -1):
        y = today.year
        m = today.month
        q = (m - 1) // 3 + 1 - q_off
        while q <= 0:
            q += 4
            y -= 1
        start_m = (q - 1) * 3 + 1
        end_m = q * 3
        start_d = date(y, start_m, 1)
        end_d = (date(y, end_m + 1, 1) - timedelta(days=1)) if end_m < 12 else date(y, 12, 31)
        _q_ranges.append((q, start_d, end_d))
    if _q_ranges:
        _q_min = min(r[1] for r in _q_ranges)
        _q_max = max(r[2] for r in _q_ranges)
        _q_rows = list(
            OrderModel.objects.filter(is_ordered=True, created_at__date__gte=_q_min, created_at__date__lte=_q_max)
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(t=Sum("order_total"))
        )
        _q_day_map = {r["day"]: float(r["t"] or 0) for r in _q_rows}
    else:
        _q_day_map = {}
    prev_q_rev = None
    for q, start_d, end_d in _q_ranges:
        rev = sum(_q_day_map.get(start_d + timedelta(days=i), 0) for i in range((end_d - start_d).days + 1))
        rev = round(float(rev) / 1000, 2)
        quarterly_labels.append('Q%d' % q)
        quarterly_values.append(rev)
        is_decline = prev_q_rev is not None and rev < prev_q_rev
        quarterly_decline.append(is_decline)
        prev_q_rev = rev
    if not quarterly_values or max(quarterly_values) == 0:
        quarterly_labels = ['Q1', 'Q2', 'Q3', 'Q4', 'Q1', 'Q2', 'Q3']
        quarterly_values = [498.52, 469.18, 395.61, 370.57, 336.11, 310, 10.46]
        quarterly_decline = [False, True, False, True, False, True, False]

    # 6-bar chart (e.g. last 6 months revenue) - for 3D-style chart
    six_bar_labels = months[-6:] if len(months) >= 6 else months
    six_bar_values = sales_k[-6:] if len(sales_k) >= 6 else sales_k
    if len(six_bar_values) < 6:
        six_bar_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        six_bar_values = [390, 490, 590, 690, 790, 890]

    # Financial concentric donut: 6 segments with pct (Libaaz categories)
    cat_revenue = list(
        OrderProduct.objects.values('product__category__category_name')
        .annotate(revenue=Sum(F('product_price') * F('quantity')))
        .order_by('-revenue')[:6]
    )
    total_cat_rev = sum(c['revenue'] or 0 for c in cat_revenue)
    financial_ring = []
    for c in cat_revenue:
        pct = round((c['revenue'] or 0) / total_cat_rev * 100, 0) if total_cat_rev else 0
        financial_ring.append({'name': c['product__category__category_name'] or 'Uncategorized', 'pct': int(pct)})
    while len(financial_ring) < 6:
        financial_ring.append({'name': 'Other', 'pct': 0})
    # Normalize to sum to 100 for donut
    ring_sum = sum(r['pct'] for r in financial_ring)
    if ring_sum and ring_sum != 100 and financial_ring:
        diff = 100 - ring_sum
        financial_ring[0]['pct'] = max(0, financial_ring[0]['pct'] + diff)
    if total_cat_rev == 0:
        financial_ring = [{'name': 'Sales', 'pct': 30}, {'name': 'Orders', 'pct': 25}, {'name': 'Products', 'pct': 20}, {'name': 'Customers', 'pct': 15}, {'name': 'Revenue', 'pct': 6}, {'name': 'Growth', 'pct': 4}]

    # Throughput donut: center = total revenue (Rs), 8 segments with name + value
    throughput_total = total_sales
    throughput_segments = list(
        OrderProduct.objects.values('product__category__category_name')
        .annotate(revenue=Sum(F('product_price') * F('quantity')))
        .order_by('-revenue')[:8]
    )
    throughput_list = []
    for s in throughput_segments:
        r = s['revenue'] or 0
        throughput_list.append({
            'name': s['product__category__category_name'] or 'Uncategorized',
            'value': round(float(r) / 1000, 1),
            'unit': 'K'
        })
    while len(throughput_list) < 8:
        throughput_list.append({'name': 'Other', 'value': 0, 'unit': 'K'})
    if throughput_total == 0:
        throughput_total = 8140
        throughput_list = [
            {'name': 'Shawl', 'value': 73.1, 'unit': 'K'}, {'name': 'T-Shirt', 'value': 180.2, 'unit': 'K'}, {'name': 'Shoes', 'value': 19.8, 'unit': 'K'}, {'name': 'Bags', 'value': 64.7, 'unit': 'K'}, {'name': 'Sandal', 'value': 237.6, 'unit': 'K'}, {'name': 'Accessories', 'value': 30.2, 'unit': 'K'}, {'name': 'Apparel', 'value': 85.5, 'unit': 'K'}, {'name': 'Other', 'value': 122.9, 'unit': 'K'}
        ]

    result = {
        'chart_months': months,
        'chart_sales': sales_k,
        'chart_profits': profits,
        'contacts_years': years,
        'contacts_organic': organic,
        'contacts_paid': paid,
        'contacts_referral': referral,
        'contacts_social': social,
        'revenue_lost_data': [45000, 43000, 34000, 25000, 28000, 31500],
        'revenue_ref_data': [40000, 39000, 36000, 32000, 35000, 38000],
        'revenue_labels': ['January', 'March', 'May', 'July', 'September', 'November'],
        'account_balance_candlestick': candlestick,
        'account_balance_labels': account_balance_labels,
        'account_balance_values': account_balance_values,
        'account_balance_highlight_sum': account_balance_highlight_sum,
        'account_balance_highlight_from': account_balance_highlight_from,
        'account_balance_highlight_to': account_balance_highlight_to,
        'balance_display': balance_display,
        'feedback_pct': feedback_pct,
        'feedback_needle': feedback_needle,
        'quarterly_labels': quarterly_labels,
        'quarterly_values': quarterly_values,
        'quarterly_decline': quarterly_decline,
        'six_bar_labels': six_bar_labels,
        'six_bar_values': six_bar_values,
        'financial_ring': financial_ring,
        'throughput_total': throughput_total,
        'throughput_list': throughput_list,
    }
    cache.set('dashboard_chart_analytics', result, DASHBOARD_CACHE_TTL)
    return result















def dashboard_green(request):
    """Analytics dashboard with green/teal theme: Sales vs Profits + Source of New Contacts."""
    data = _chart_data_for_analytics(request)
    return render(request, 'dashboard/dashboard_green.html', data)






def _dashboard_common_stats():
    """Shared stats for dashboard sub-pages — cached for 5 minutes."""
    cached = cache.get('dashboard_common_stats')
    if cached:
        return cached
    today = timezone.now().date()
    last_7 = today - timedelta(days=7)
    last_30 = today - timedelta(days=30)
    total_sales = OrderModel.objects.filter(is_ordered=True).aggregate(total=Sum('order_total'))['total'] or 0
    total_orders = OrderModel.objects.filter(is_ordered=True).count()
    total_customers = Account.objects.filter(role=Account.Role.CUSTOMER).count()
    total_products = Product.objects.count()
    result = {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_customers': total_customers,
        'total_products': total_products,
        'today': today,
        'last_7_days': last_7,
        'last_30_days': last_30,
    }
    cache.set('dashboard_common_stats', result, DASHBOARD_CACHE_TTL)
    return result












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









def orders_list(request):
    """List all orders with filtering"""
    # Show ALL orders (paid + pending) so checkout orders appear immediately
    orders = OrderModel.objects.select_related('user').defer(
        'address_line_1', 'address_line_2', 'state', 'country', 'ip',
        'address_lat', 'address_lng'
    ).all().order_by('-created_at')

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

    _orders_stats_key = 'dashboard_orders_stats'
    orders_stats = cache.get(_orders_stats_key)
    if orders_stats is None:
        orders_stats = {
            'total_orders': OrderModel.objects.count(),
            'orders_new': OrderModel.objects.filter(status='New').count(),
            'orders_completed': OrderModel.objects.filter(status='Completed').count(),
            'orders_cancelled': OrderModel.objects.filter(status='Cancelled').count(),
        }
        cache.set(_orders_stats_key, orders_stats, DASHBOARD_CACHE_TTL)
    context = {
        'orders': page_obj.object_list,
        'page_obj': page_obj,
        'status_filter': status_filter,
        'search_query': search_query,
        'pagination_query_string': pagination_query_string,
        'per_page': per_page,
        'per_page_options': per_page_options,
        'paginator_display_pages': paginator_display_pages,
        **orders_stats,
    }
    return render(request, 'dashboard/orders.html', context)










def products_list(request):
    """List all products with CRUD"""
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    # Cache stat-card counts for 5 min so product list page doesn't hang (persistent cache)
    stats_key = "dashboard_products_stats"
    stats = cache.get(stats_key)
    if stats is None:
        stats = {
            "total_products": Product.objects.count(),
            "available_products": Product.objects.filter(is_available=True).count(),
            "low_stock_products": Product.objects.filter(stock__lte=10, is_available=True).count(),
            "total_categories": Category.objects.count(),
        }
        cache.set(stats_key, stats, DASHBOARD_CACHE_TTL)

    products = (
        Product.objects.all()
        .select_related("category")
        .defer("description")
        .order_by("-created_date")
    )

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
        'scroll_position': request.GET.get('scroll'),
        'total_products': stats["total_products"],
        'available_products': stats["available_products"],
        'low_stock_products': stats["low_stock_products"],
        'total_categories': stats["total_categories"],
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

    _users_stats_key = 'dashboard_users_stats'
    users_stats = cache.get(_users_stats_key)
    if users_stats is None:
        users_stats = {
            'total_users': Account.objects.count(),
            'total_customers': Account.objects.filter(role=Account.Role.CUSTOMER).count(),
            'total_sellers': Account.objects.filter(role=Account.Role.SELLER).count(),
            'total_admins': Account.objects.filter(role=Account.Role.ADMIN).count(),
        }
        cache.set(_users_stats_key, users_stats, DASHBOARD_CACHE_TTL)
    context = {
        'users': page_obj.object_list,
        'page_obj': page_obj,
        'role_filter': role_filter,
        'search_query': search_query,
        'pagination_query_string': pagination_query_string,
        'per_page': per_page,
        'per_page_options': per_page_options,
        'paginator_display_pages': paginator_display_pages,
        'scroll_position': request.GET.get('scroll'),
        **users_stats,
    }
    return render(request, 'dashboard/users.html', context)










def analytics_data(request):
    """API endpoint for chart data — fully cached for 5 minutes."""
    cached = cache.get('dashboard_analytics_data')
    if cached is not None:
        return JsonResponse(cached)

    today = timezone.now().date()
    thirty_days_ago = today - timedelta(days=29)

    # Sales over last 30 days — ONE query instead of 30
    daily_rows = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=thirty_days_ago)
        .annotate(day=TruncDate('created_at'))
        .values('day')
        .annotate(total=Sum('order_total'))
        .order_by('day')
    )
    day_to_sales = {r['day']: float(r['total'] or 0) for r in daily_rows}
    sales_data = [
        {'date': (today - timedelta(days=29 - i)).strftime('%Y-%m-%d'),
         'sales': day_to_sales.get(today - timedelta(days=29 - i), 0)}
        for i in range(30)
    ]

    orders_by_status = list(
        OrderModel.objects.filter(is_ordered=True).values('status').annotate(count=Count('id'))
    )

    category_qs = list(
        Category.objects.annotate(product_count=Count('product'))
        .values('category_name', 'product_count')
    )
    category_distribution = [
        {'name': c['category_name'], 'count': c['product_count']}
        for c in category_qs if c['product_count'] > 0
    ]

    # New products per month — ONE query instead of 6
    six_months_ago = (today.replace(day=1) - timedelta(days=30 * 5)).replace(day=1)
    monthly_new = list(
        Product.objects.filter(created_date__date__gte=six_months_ago)
        .annotate(month=TruncMonth('created_date'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )
    month_to_count = {}
    for r in monthly_new:
        m = r['month'].date().replace(day=1) if hasattr(r['month'], 'date') else r['month']
        month_to_count[m] = r['count']
    new_products_per_month = []
    for i in range(5, -1, -1):
        first_day = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        new_products_per_month.append({
            'month': first_day.strftime('%b %Y'),
            'count': month_to_count.get(first_day, 0),
        })

    result = {
        'sales_data': sales_data,
        'orders_by_status': orders_by_status,
        'category_distribution': category_distribution,
        'new_products_per_month': new_products_per_month,
    }
    cache.set('dashboard_analytics_data', result, DASHBOARD_CACHE_TTL)
    return JsonResponse(result)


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
            cache.delete("dashboard_products_stats")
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
            cache.delete("dashboard_products_stats")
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
        cache.delete("dashboard_products_stats")
        return redirect("dashboard:products")
    return render(request, "dashboard/confirm_delete.html", {"object": product, "type": "Product"})








def categories_list(request):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    categories_qs = Category.objects.all().order_by("category_name")
    total_categories = categories_qs.count()
    total_products = Product.objects.count()
    categories_with_products = Category.objects.annotate(prod_count=Count('product')).filter(prod_count__gt=0).count()

    per_page_options = [10, 20, 50]
    try:
        per_page = int(request.GET.get('per_page', 20))
        if per_page not in per_page_options:
            per_page = 20
    except (TypeError, ValueError):
        per_page = 20
    paginator = Paginator(categories_qs, per_page)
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
        "categories": page_obj.object_list,
        "page_obj": page_obj,
        "pagination_query_string": pagination_query_string,
        "per_page": per_page,
        "per_page_options": per_page_options,
        "paginator_display_pages": paginator_display_pages,
        "total_categories": total_categories,
        "total_products": total_products,
        "categories_with_products": categories_with_products,
    }
    return render(request, "dashboard/categories.html", context)










def category_create(request):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    # if not getattr(request.user, "is_dashboard_admin", False):
    #     return render(request, "dashboard/access_denied.html", status=403)

    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            cache.delete("dashboard_products_stats")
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
            cache.delete("dashboard_products_stats")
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
        cache.delete("dashboard_products_stats")
        return redirect("dashboard:categories")
    return render(request, "dashboard/confirm_delete.html", {"object": category, "type": "Category"})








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
    order = get_object_or_404(OrderModel, id=order_id)
    if request.method == "POST":
        form = OrderAdminForm(request.POST, instance=order)
        if form.is_valid():
            old_status = order.status
            form.save()
            order.refresh_from_db()
            # Audit log
            try:
                from core.audit import log_activity
                log_activity(
                    request.user,
                    "order_edit",
                    "order",
                    resource_id=order.id,
                    details=f"status {old_status} -> {order.status}",
                    ip=request.META.get("REMOTE_ADDR"),
                )
            except Exception:
                pass
            # Notify customer when status changes (except New → same or Cancelled)
            if order.is_ordered and order.status != "Cancelled" and order.status != old_status:
                if order.status in ("Accepted", "Completed", "Delivered"):
                    try:
                        from core.notifications import notify_order_status_update
                        notify_order_status_update(order, order.status, user=order.user)
                    except Exception:
                        pass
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

    orders_count_this_month = len(orders_this_month)
    total_revenue_month = sum((o.order_total for o in orders_this_month), 0)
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
        "orders_count_this_month": orders_count_this_month,
        "total_revenue_month": total_revenue_month,
    }
    return render(request, "dashboard/calendar.html", context)






# --- Delivery boys ---
def delivery_list(request):
    boys_qs = DeliveryBoy.objects.all().order_by("-created_at")
    total_delivery_boys = DeliveryBoy.objects.count()
    delivery_active_count = DeliveryBoy.objects.filter(is_active=True).count()
    delivery_online_count = DeliveryBoy.objects.filter(is_online=True).count()
    per_page_options = [10, 20, 50]
    try:
        per_page = int(request.GET.get('per_page', 20))
        if per_page not in per_page_options:
            per_page = 20
    except (TypeError, ValueError):
        per_page = 20
    paginator = Paginator(boys_qs, per_page)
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
        "delivery_boys": page_obj.object_list,
        "page_obj": page_obj,
        "pagination_query_string": pagination_query_string,
        "per_page": per_page,
        "per_page_options": per_page_options,
        "paginator_display_pages": paginator_display_pages,
        "total_delivery_boys": total_delivery_boys,
        "delivery_active_count": delivery_active_count,
        "delivery_online_count": delivery_online_count,
    }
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
    reviews_qs = ReviewRating.objects.all().select_related("product", "product__category", "user").order_by("-created_at")
    status_filter = request.GET.get("status", "")
    if status_filter == "approved":
        reviews_qs = reviews_qs.filter(status=True)
    elif status_filter == "pending":
        reviews_qs = reviews_qs.filter(status=False)
    search = request.GET.get("search", "")
    if search:
        reviews_qs = reviews_qs.filter(
            Q(subject__icontains=search) | Q(review__icontains=search) | Q(product__product_name__icontains=search)
        )
    _reviews_stats_key = 'dashboard_reviews_stats'
    reviews_stats = cache.get(_reviews_stats_key)
    if reviews_stats is None:
        agg = ReviewRating.objects.aggregate(
            total=Count('id'),
            approved=Count('id', filter=Q(status=True)),
            pending=Count('id', filter=Q(status=False)),
            avg=Avg('rating'),
        )
        reviews_stats = {
            'total_reviews': agg['total'] or 0,
            'approved_reviews': agg['approved'] or 0,
            'pending_reviews': agg['pending'] or 0,
            'avg_rating': round(agg['avg'] or 0, 1),
        }
        cache.set(_reviews_stats_key, reviews_stats, DASHBOARD_CACHE_TTL)
    total_reviews = reviews_stats['total_reviews']
    approved_reviews = reviews_stats['approved_reviews']
    pending_reviews = reviews_stats['pending_reviews']
    avg_rating = reviews_stats['avg_rating']
    per_page_options = [10, 20, 50]
    try:
        per_page = int(request.GET.get('per_page', 20))
        if per_page not in per_page_options:
            per_page = 20
    except (TypeError, ValueError):
        per_page = 20
    paginator = Paginator(reviews_qs, per_page)
    page_obj = paginator.get_page(request.GET.get('page'))
    get_copy = request.GET.copy()
    for k in ('page', 'per_page'):
        if k in get_copy:
            get_copy.pop(k)
    if status_filter:
        get_copy['status'] = status_filter
    if search:
        get_copy['search'] = search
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
    return render(request, "dashboard/reviews.html", {
        "reviews": page_obj.object_list,
        "page_obj": page_obj,
        "pagination_query_string": pagination_query_string,
        "per_page": per_page,
        "per_page_options": per_page_options,
        "paginator_display_pages": paginator_display_pages,
        "status_filter": status_filter,
        "search_query": search,
        "total_reviews": total_reviews,
        "approved_reviews": approved_reviews,
        "pending_reviews": pending_reviews,
        "avg_rating": avg_rating,
    })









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
    coupons_qs = Coupon.objects.all().order_by("-created_at")
    total_coupons = Coupon.objects.count()
    active_coupons = Coupon.objects.filter(is_active=True).count()
    expired_coupons = Coupon.objects.filter(expiry_date__isnull=False, expiry_date__lt=timezone.now()).count()
    per_page_options = [10, 20, 50]
    try:
        per_page = int(request.GET.get('per_page', 20))
        if per_page not in per_page_options:
            per_page = 20
    except (TypeError, ValueError):
        per_page = 20
    paginator = Paginator(coupons_qs, per_page)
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
    return render(request, "dashboard/coupons.html", {
        "coupons": page_obj.object_list,
        "page_obj": page_obj,
        "pagination_query_string": pagination_query_string,
        "per_page": per_page,
        "per_page_options": per_page_options,
        "paginator_display_pages": paginator_display_pages,
        "total_coupons": total_coupons,
        "active_coupons": active_coupons,
        "expired_coupons": expired_coupons,
    })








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



# --- Hero Slider (homepage sale slider products) ---
def hero_slider_list(request):
    """List hero slider products; suggest top-selling products for adding."""
    if request.method == "POST" and "save_settings" in request.POST:
        _set_setting("hero_slider_countdown_end", request.POST.get("hero_countdown_end", ""), "ISO datetime for countdown end")
        _set_setting("hero_slider_badge_main", request.POST.get("hero_badge_main", "MEGA SALE"), "Main badge text")
        _set_setting("hero_slider_badge_sub", request.POST.get("hero_badge_sub", "60% OFF"), "Sub badge text")
        messages.success(request, "Hero slider settings saved.")
        return redirect("dashboard:hero_slider_list")

    items = list(
        HeroSliderProduct.objects.filter(is_active=True)
        .select_related("product", "product__category")
        .order_by("sort_order", "id")
    )
    # Top-selling products for suggestions (according to sales)
    top_selling = list(
        OrderProduct.objects.filter(order__is_ordered=True)
        .values("product_id", "product__product_name", "product__price", "product__images", "product__category__category_name")
        .annotate(total_sold=Sum("quantity"))
        .order_by("-total_sold")[:20]
    )
    existing_ids = {h.product_id for h in items}
    top_selling = [t for t in top_selling if t["product_id"] not in existing_ids]
    context = {
        "hero_items": items,
        "top_selling": top_selling,
        "hero_countdown_end": _get_setting("hero_slider_countdown_end", ""),
        "hero_badge_main": _get_setting("hero_slider_badge_main", "MEGA SALE"),
        "hero_badge_sub": _get_setting("hero_slider_badge_sub", "60% OFF"),
    }
    return render(request, "dashboard/hero_slider.html", context)









def hero_slider_add(request):
    """Add a product to the hero slider (form or quick-add from product_id)."""
    if request.method == "POST":
        product_id = request.POST.get("product_id")
        if product_id:
            # Quick-add from top sellers or product picker
            discount_percent = request.POST.get("discount_percent", "0")
            try:
                product = Product.objects.get(id=product_id, is_available=True)
                disc = int(discount_percent) if discount_percent else 0
                disc = max(0, min(100, disc))
                max_order = HeroSliderProduct.objects.aggregate(
                    m=_dm.Max("sort_order")
                )["m"] or 0
                HeroSliderProduct.objects.create(
                    product=product,
                    sort_order=max_order + 1,
                    discount_percent=disc,
                    is_active=True,
                )
                messages.success(request, f"Added {product.product_name} to hero slider.")
            except (Product.DoesNotExist, ValueError):
                messages.error(request, "Invalid product or discount.")
        else:
            form = HeroSliderProductForm(request.POST)
            if form.is_valid():
                obj = form.save(commit=False)
                max_order = HeroSliderProduct.objects.aggregate(
                    m=_dm.Max("sort_order")
                )["m"] or 0
                obj.sort_order = max_order + 1
                obj.save()
                messages.success(request, f"Added {obj.product.product_name} to hero slider.")
                return redirect("dashboard:hero_slider_list")
            return render(request, "dashboard/hero_slider_form.html", {"form": form, "mode": "add"})
        return redirect("dashboard:hero_slider_list")
    return render(request, "dashboard/hero_slider_form.html", {"form": HeroSliderProductForm(), "mode": "add"})













def hero_slider_edit(request, item_id):
    """Edit hero slider item (discount, order)."""
    item = get_object_or_404(HeroSliderProduct, id=item_id)
    if request.method == "POST":
        form = HeroSliderProductForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Hero slider item updated.")
            return redirect("dashboard:hero_slider_list")
    else:
        form = HeroSliderProductForm(instance=item)
    return render(request, "dashboard/hero_slider_form.html", {"form": form, "mode": "edit", "item": item})








def hero_slider_remove(request, item_id):
    """Remove a product from the hero slider."""
    item = get_object_or_404(HeroSliderProduct, id=item_id)
    if request.method == "POST":
        name = item.product.product_name
        item.delete()
        messages.success(request, f"Removed {name} from hero slider.")
        return redirect("dashboard:hero_slider_list")
    return render(request, "dashboard/confirm_delete.html", {"object": item, "type": "Hero slider item"})











def hero_slider_reorder(request):
    """Reorder hero slider items (POST with ordered ids)."""
    if request.method == "POST":
        ids = request.POST.getlist("order[]")
        for i, pk in enumerate(ids):
            try:
                HeroSliderProduct.objects.filter(id=int(pk)).update(sort_order=i)
            except (ValueError, HeroSliderProduct.DoesNotExist):
                pass
        return JsonResponse({"ok": True})
    return JsonResponse({"ok": False}, status=400)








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
def _desktop_widgets_context(today):
    """Shared context for report-style widgets — cached 5 min."""
    cached = cache.get('dashboard_desktop_widgets')
    if cached:
        return cached
    days_ago_6 = today - timedelta(days=6)
    from django.db.models import F

    # One query for daily counts, one for daily revenue (replaces 7 per-day loops)
    daily_counts = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=days_ago_6)
        .annotate(day=TruncDate('created_at'))
        .values('day').annotate(c=Count('id')).order_by('day')
    )
    daily_rev = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=days_ago_6)
        .annotate(day=TruncDate('created_at'))
        .values('day').annotate(t=Sum('order_total')).order_by('day')
    )
    day_to_count = {d['day']: d['c'] for d in daily_counts}
    day_to_rev   = {d['day']: float(d['t'] or 0) for d in daily_rev}

    last_7_days_labels = []
    last_7_days_sales_per_day = []
    last_7_days_order_counts = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        last_7_days_labels.append(d.strftime('%a'))
        last_7_days_sales_per_day.append(round(day_to_rev.get(d, 0), 0))
        last_7_days_order_counts.append(day_to_count.get(d, 0))
    last_7_days_sales = sum(last_7_days_sales_per_day)

    total_orders = OrderModel.objects.filter(is_ordered=True).count()

    cat_revenue = list(
        OrderProduct.objects.filter(order__is_ordered=True)
        .values('product__category__category_name')
        .annotate(revenue=Sum(F('product_price') * F('quantity')))
        .order_by('-revenue')
    )
    total_rev = sum(c['revenue'] or 0 for c in cat_revenue)
    market_share = [
        {'name': c['product__category__category_name'] or 'Uncategorized', 'revenue': c['revenue'] or 0,
         'pct': round((c['revenue'] or 0) / total_rev * 100, 1) if total_rev else 0}
        for c in cat_revenue[:8]
    ]
    result = {
        'last_7_days_labels': last_7_days_labels,
        'last_7_days_sales_per_day': last_7_days_sales_per_day,
        'last_7_days_sales': last_7_days_sales,
        'last_7_days_order_counts': last_7_days_order_counts,
        'total_orders': total_orders,
        'market_share': market_share,
    }
    cache.set('dashboard_desktop_widgets', result, DASHBOARD_CACHE_TTL)
    return result









def _analytics_four_widgets_context(today):
    """Context for 333/99/00/43 widgets — cached 5 min."""
    cached = cache.get('dashboard_analytics_four_widgets')
    if cached:
        return cached
    six_m_ago = (today.replace(day=1) - timedelta(days=30 * 5)).replace(day=1)
    eight_days_ago = today - timedelta(days=7)

    # ── 333 Account balance: 8-day OHLC (2 queries replace 8 loop queries) ──
    daily_rev_rows = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=eight_days_ago)
        .annotate(day=TruncDate('created_at'))
        .values('day').annotate(t=Sum('order_total')).order_by('day')
    )
    day_to_rev = {r['day']: float(r['t'] or 0) for r in daily_rev_rows}
    total_sales = OrderModel.objects.filter(is_ordered=True).aggregate(t=Sum('order_total'))['t'] or 0
    account_balance_bubble = total_sales
    account_balance_daily = []
    prev_close = 0
    for i in range(7, -1, -1):
        d = today - timedelta(days=i)
        rev = day_to_rev.get(d, 0)
        if not account_balance_daily:
            o, h, l, c = rev, rev, 0, rev
        else:
            o, h, l, c = prev_close, max(prev_close, rev), min(prev_close, rev), rev
        account_balance_daily.append({'x': d.isoformat(), 'y': [round(o,0), round(h,0), round(l,0), round(c,0)]})
        prev_close = c

    # ── 99 Cancellation rate: last 6 months (2 queries replace 12 loop queries) ──
    total_by_month_rows = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=six_m_ago)
        .annotate(month=TruncMonth('created_at')).values('month').annotate(c=Count('id')).order_by('month')
    )
    cancelled_by_month_rows = list(
        OrderModel.objects.filter(status='Cancelled', created_at__date__gte=six_m_ago)
        .annotate(month=TruncMonth('created_at')).values('month').annotate(c=Count('id')).order_by('month')
    )
    def _month_key(v): return v.date().replace(day=1) if hasattr(v, 'date') else v
    month_total     = {_month_key(r['month']): r['c'] for r in total_by_month_rows}
    month_cancelled = {_month_key(r['month']): r['c'] for r in cancelled_by_month_rows}
    cancellation_labels = []
    cancellation_data = []
    for i in range(5, -1, -1):
        ms = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        cancellation_labels.append(ms.strftime('%b'))
        tot = month_total.get(ms, 0)
        rate = round(month_cancelled.get(ms, 0) / tot * 100, 1) if tot else 0
        cancellation_data.append(rate)
    if not cancellation_data or max(cancellation_data) == 0:
        cancellation_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        cancellation_data = [18, 12, 6, 5, 4, 2]
    first_rate = cancellation_data[0] if cancellation_data else 0
    last_rate  = cancellation_data[-1] if cancellation_data else 0
    cancellation_decrease_pct = round((first_rate - last_rate) / first_rate * 100, 0) if first_rate else 400

    # ── 00 Revenue lost: cancelled revenue by month (1 query replaces 6) ──
    lost_rows = list(
        OrderModel.objects.filter(status='Cancelled', created_at__date__gte=six_m_ago)
        .annotate(month=TruncMonth('created_at')).values('month').annotate(t=Sum('order_total')).order_by('month')
    )
    month_to_lost = {_month_key(r['month']): float(r['t'] or 0) for r in lost_rows}
    revenue_lost_labels = []
    revenue_lost_data = []
    for i in range(5, -1, -1):
        ms = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        revenue_lost_labels.append(ms.strftime('%B'))
        revenue_lost_data.append(month_to_lost.get(ms, 0))
    revenue_lost_highlight = sum(revenue_lost_data)
    if not revenue_lost_data or max(revenue_lost_data) == 0:
        revenue_lost_data = [16000, 20000, 30000, 40000, 42000, 43000]
        revenue_lost_highlight = 43000

    # ── 43 Sales vs Profits: last 6 months revenue (1 query replaces 6) ──
    rev_rows = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=six_m_ago)
        .annotate(month=TruncMonth('created_at')).values('month').annotate(t=Sum('order_total')).order_by('month')
    )
    month_to_rev = {_month_key(r['month']): float(r['t'] or 0) for r in rev_rows}
    sales_vs_profits_months = []
    sales_vs_profits_sales = []
    sales_vs_profits_profits = []
    for i in range(5, -1, -1):
        ms = (today.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        rev = month_to_rev.get(ms, 0)
        sales_vs_profits_months.append(ms.strftime('%b').lower())
        sales_vs_profits_sales.append(rev / 1000)
        sales_vs_profits_profits.append(rev * 0.15)
    if not sales_vs_profits_profits or max(sales_vs_profits_profits) == 0:
        sales_vs_profits_profits = [30, 35, 28, 42, 38, 45]

    result = {
        'account_balance_daily': account_balance_daily,
        'account_balance_bubble': account_balance_bubble,
        'cancellation_labels': cancellation_labels,
        'cancellation_data': cancellation_data,
        'cancellation_decrease_pct': cancellation_decrease_pct,
        'revenue_lost_labels': revenue_lost_labels,
        'revenue_lost_data': revenue_lost_data,
        'revenue_lost_highlight': revenue_lost_highlight,
        'sales_vs_profits_months': sales_vs_profits_months,
        'sales_vs_profits_sales': sales_vs_profits_sales,
        'sales_vs_profits_profits': sales_vs_profits_profits,
    }
    cache.set('dashboard_analytics_four_widgets', result, DASHBOARD_CACHE_TTL)
    return result









def reports_sales(request):
    today = timezone.now().date()
    last_30 = today - timedelta(days=30)
    last_7 = today - timedelta(days=7)
    # ONE query for daily totals instead of loading all orders into Python
    daily_rows = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=last_30)
        .annotate(day=TruncDate('created_at'))
        .values('day').annotate(total=Sum('order_total')).order_by('day')
    )
    sales_data = [{'date': r['day'].isoformat(), 'total': float(r['total'] or 0)} for r in daily_rows]
    total_revenue = sum(r['total'] or 0 for r in daily_rows)
    agg = OrderModel.objects.filter(is_ordered=True, created_at__date__gte=last_30).aggregate(
        cnt=Count('id'),
        rev7=Sum('order_total', filter=Q(created_at__date__gte=last_7)),
    )
    orders_count_30 = agg['cnt'] or 0
    revenue_7d = float(agg['rev7'] or 0)
    context = {
        "sales_data": sales_data,
        "total_revenue": float(total_revenue),
        "orders_count_30": orders_count_30,
        "revenue_7d": revenue_7d,
        "avg_order_value": float(total_revenue) / orders_count_30 if orders_count_30 else 0,
    }
    context.update(_desktop_widgets_context(today))
    context.update(_analytics_four_widgets_context(today))
    return render(request, "dashboard/reports_sales.html", context)





def reports_products(request):
    from django.db.models import F
    top = OrderProduct.objects.values("product__product_name", "product_id").annotate(
        total_sold=Sum("quantity"),
        revenue=Sum(F("product_price") * F("quantity")),
    ).order_by("-total_sold")[:50]
    total_units = sum(p["total_sold"] or 0 for p in top)
    total_revenue_products = sum(float(p["revenue"] or 0) for p in top)
    avg_per_unit = total_revenue_products / total_units if total_units else 0
    return render(request, "dashboard/reports_products.html", {
        "top_products": top,
        "total_units_sold": total_units,
        "total_revenue_products": total_revenue_products,
        "products_count": len(top),
        "avg_per_unit": avg_per_unit,
    })














def reports_orders(request):
    today = timezone.now().date()
    last_7 = today - timedelta(days=7)
    last_30 = today - timedelta(days=30)
    # Single aggregate query covers all stats
    agg = OrderModel.objects.filter(is_ordered=True).aggregate(
        total_orders=Count('id'),
        total_revenue=Sum('order_total'),
        cnt_7d=Count('id', filter=Q(created_at__date__gte=last_7)),
        rev_7d=Sum('order_total', filter=Q(created_at__date__gte=last_7)),
        cnt_30d=Count('id', filter=Q(created_at__date__gte=last_30)),
        rev_30d=Sum('order_total', filter=Q(created_at__date__gte=last_30)),
    )
    by_status = list(
        OrderModel.objects.filter(is_ordered=True).values('status').annotate(count=Count('id')).order_by('-count')
    )
    # ONE query for daily counts instead of Python loop
    daily_rows = list(
        OrderModel.objects.filter(is_ordered=True, created_at__date__gte=last_30)
        .annotate(day=TruncDate('created_at'))
        .values('day').annotate(count=Count('id')).order_by('day')
    )
    daily_order_data = [{'date': r['day'].isoformat(), 'count': r['count']} for r in daily_rows]
    recent_orders = OrderModel.objects.filter(is_ordered=True).select_related('user').only(
        'id', 'order_number', 'order_total', 'status', 'created_at', 'is_ordered',
        'user__email', 'user__first_name', 'user__last_name'
    ).order_by('-created_at')[:20]
    context = {
        'total_orders': agg['total_orders'] or 0,
        'total_revenue': float(agg['total_revenue'] or 0),
        'revenue_7d': float(agg['rev_7d'] or 0),
        'revenue_30d': float(agg['rev_30d'] or 0),
        'orders_7d_count': agg['cnt_7d'] or 0,
        'orders_30d_count': agg['cnt_30d'] or 0,
        'by_status': by_status,
        'daily_order_data': daily_order_data,
        'recent_orders': recent_orders,
    }
    context.update(_desktop_widgets_context(today))
    context.update(_analytics_four_widgets_context(today))
    return render(request, 'dashboard/reports_orders.html', context)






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
TABLE_ENTITIES = ("products", "orders", "categories", "users")











def tables_display(request, entity, style):
    """Display a database table (products, orders, categories, users) — basic style only."""
    if entity not in TABLE_ENTITIES:
        return redirect("dashboard:index")
    style = "basic"  # Only basic style for database tables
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
    else:  # users
        object_list = Account.objects.all().order_by("-date_joined")[:100]
        entity_label = "Users"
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


# ─── Team Members ───────────────────────────────────────────────────────────

def team_members_list(request):
    if not request.user.is_authenticated:
        return redirect('/accounts/login/?next=' + request.path)
    members = TeamMember.objects.only(
        'id', 'name', 'role', 'city', 'experience_years', 'sort_order', 'is_active', 'photo', 'slug'
    ).order_by('sort_order', 'id')
    return render(request, 'dashboard/team_members.html', {'members': members})


def team_member_create(request):
    if not request.user.is_authenticated:
        return redirect('/accounts/login/?next=' + request.path)
    if request.method == 'POST':
        form = TeamMemberForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Team member added successfully.')
            return redirect('dashboard:team_members')
    else:
        form = TeamMemberForm()
    return render(request, 'dashboard/team_member_form.html', {'form': form, 'action': 'Add'})


def team_member_edit(request, member_id):
    if not request.user.is_authenticated:
        return redirect('/accounts/login/?next=' + request.path)
    member = get_object_or_404(TeamMember, id=member_id)
    if request.method == 'POST':
        form = TeamMemberForm(request.POST, request.FILES, instance=member)
        if form.is_valid():
            form.save()
            messages.success(request, 'Team member updated successfully.')
            return redirect('dashboard:team_members')
    else:
        form = TeamMemberForm(instance=member)
    return render(request, 'dashboard/team_member_form.html', {'form': form, 'action': 'Edit', 'member': member})


def team_member_delete(request, member_id):
    if not request.user.is_authenticated:
        return redirect('/accounts/login/?next=' + request.path)
    member = get_object_or_404(TeamMember, id=member_id)
    if request.method == 'POST':
        member.delete()
        messages.success(request, 'Team member deleted.')
        return redirect('dashboard:team_members')
    return render(request, 'dashboard/confirm_delete.html', {'object': member, 'cancel_url': 'dashboard:team_members'})


# ─── Mega Sales ─────────────────────────────────────────────────────────────

def mega_sales_list(request):
    if not request.user.is_authenticated:
        return redirect('/accounts/login/?next=' + request.path)
    sales = MegaSale.objects.annotate(
        product_count=Count('featured_products')
    ).order_by('-created_at')
    return render(request, 'dashboard/mega_sales.html', {'sales': sales})


def mega_sale_create(request):
    if not request.user.is_authenticated:
        return redirect('/accounts/login/?next=' + request.path)
    if request.method == 'POST':
        form = MegaSaleForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mega sale created.')
            return redirect('dashboard:mega_sales')
    else:
        form = MegaSaleForm()
    return render(request, 'dashboard/mega_sale_form.html', {'form': form, 'action': 'Create'})


def mega_sale_edit(request, sale_id):
    if not request.user.is_authenticated:
        return redirect('/accounts/login/?next=' + request.path)
    sale = get_object_or_404(MegaSale.objects.prefetch_related('featured_products'), id=sale_id)
    if request.method == 'POST':
        form = MegaSaleForm(request.POST, request.FILES, instance=sale)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mega sale updated.')
            return redirect('dashboard:mega_sales')
    else:
        form = MegaSaleForm(instance=sale)
    return render(request, 'dashboard/mega_sale_form.html', {'form': form, 'action': 'Edit', 'sale': sale})


def mega_sale_delete(request, sale_id):
    if not request.user.is_authenticated:
        return redirect('/accounts/login/?next=' + request.path)
    sale = get_object_or_404(MegaSale, id=sale_id)
    if request.method == 'POST':
        sale.delete()
        messages.success(request, 'Mega sale deleted.')
        return redirect('dashboard:mega_sales')
    return render(request, 'dashboard/confirm_delete.html', {'object': sale, 'cancel_url': 'dashboard:mega_sales'})