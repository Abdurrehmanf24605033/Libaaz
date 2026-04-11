"""
=============================================================================
API URL ROUTING (api/urls.py)
=============================================================================

CONCEPT: URL Configuration / Routing
------------------------------------
In Django, urls.py defines which URL path (e.g. /api/products/) maps to which
view function. When a client sends an HTTP request to a URL, Django uses
this file to find the correct view that will handle the request and return
a response.

WHY WE USE IT:
- Single place to see all API endpoints (documentation and maintenance).
- Clean URLs (e.g. /api/cart/add/ instead of query params).
- Named routes (name="product_list") allow reverse URL lookup in code and
  in frontend without hardcoding paths.
- Separates "what URL was requested" from "how we handle it" (views).

HOW IT WORKS (basic to up):
1. Django's main urls.py (project) includes this app's urls via include().
2. Incoming request path is matched against each path() pattern from top to bottom.
3. First match wins; the associated view is called with captured values (e.g. product_id).
4. path("products/<int:product_id>/", ...) captures an integer and passes it as
   keyword argument product_id to the view.
"""

from django.urls import path, include

# JWT (JSON Web Token) views from django-rest-framework-simplejwt:
# - TokenObtainPairView: POST with username+password → returns access + refresh tokens.
# - TokenRefreshView: POST with refresh token → returns new access token.
# We use JWT so mobile/desktop apps can authenticate without sessions (stateless).
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views       # Auth: register, health
from . import product_views  # Product listing, detail, featured
from . import cart_views    # Cart, categories, wishlist, compare, orders
from . import admin_views   # Staff-only admin endpoints
from . import analytics_views

# app_name: Used for namespacing. Reverse lookup becomes api:product_list → /api/products/
app_name = "api"

urlpatterns = [
    # --- API v1 (versioned; preferred for new clients) ---
    path("v1/", include("api.v1.urls")),

    # --- Legacy paths (backward compatible; same handlers as v1) ---
    path("health/", views.health, name="health"),

    # --- AUTH (JWT-based for API clients) ---
    path("auth/register/", views.register, name="register"),
    path("auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # --- PRODUCTS (public read) ---
    path("products/", product_views.product_list, name="product_list"),
    path("products/featured/", product_views.featured_products, name="featured_products"),
    path("products/showcase/", product_views.showcase_sections, name="showcase_sections"),
    path("products/<int:product_id>/", product_views.product_detail_api, name="product_detail"),
    path("home/reviews/", product_views.home_reviews, name="home_reviews"),
    path("products/<int:product_id>/reviews/", product_views.product_reviews, name="product_reviews"),
    path("products/<int:product_id>/reviews/submit/", product_views.submit_review, name="submit_review"),

    # --- CATEGORIES (public) ---
    path("categories/", cart_views.category_list, name="category_list"),

    # --- CART (anonymous allowed; use X-Cart-Id header for guest cart) ---
    path("cart/", cart_views.cart_list, name="cart_list"),
    path("cart/add/", cart_views.cart_add, name="cart_add"),
    path("cart/<int:item_id>/", cart_views.cart_item_detail, name="cart_item_detail"),

    # --- WISHLIST (anonymous or authenticated) ---
    path("wishlist/", cart_views.wishlist_list, name="wishlist_list"),
    path("wishlist/<int:product_id>/", cart_views.wishlist_toggle, name="wishlist_toggle"),

    # --- COMPARE (anonymous or authenticated) ---
    path("compare/", cart_views.compare_list, name="compare_list"),
    path("compare/<int:product_id>/", cart_views.compare_toggle, name="compare_toggle"),

    # --- ORDERS ---
    path("orders/", cart_views.order_create, name="order_create"),   # POST checkout
    path("orders/list/", cart_views.order_list, name="order_list"),  # GET my orders (auth required)
    path("orders/<int:order_id>/", cart_views.order_detail, name="order_detail"),

    # --- ADMIN (staff only; for desktop admin app) ---
    path("admin/stats/", admin_views.admin_dashboard_stats, name="admin_stats"),
    path("admin/products/", admin_views.admin_products, name="admin_products"),
    path("admin/orders/", admin_views.admin_orders, name="admin_orders"),
    path("admin/categories/", admin_views.admin_categories, name="admin_categories"),
    path("admin/users/", admin_views.admin_users, name="admin_users"),
    path("admin/low-stock/", admin_views.admin_low_stock, name="admin_low_stock"),
    path("admin/analytics/sales/", analytics_views.admin_analytics_sales, name="admin_analytics_sales"),
    path("admin/analytics/export/pdf/", analytics_views.admin_analytics_export_pdf, name="admin_analytics_export_pdf"),
    path("admin/analytics/export/excel/", analytics_views.admin_analytics_export_excel, name="admin_analytics_export_excel"),
]
