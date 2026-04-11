"""
API v1 URL routing.
All endpoints under /api/v1/ for versioning.
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from api import views
from api import product_views
from api import cart_views
from api import admin_views
from api import analytics_views

app_name = "api_v1"

urlpatterns = [
    path("health/", views.health, name="health"),

    path("auth/register/", views.register, name="register"),
    path("auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    path("products/", product_views.product_list, name="product_list"),
    path("products/featured/", product_views.featured_products, name="featured_products"),
    path("products/showcase/", product_views.showcase_sections, name="showcase_sections"),
    path("products/<int:product_id>/", product_views.product_detail_api, name="product_detail"),
    path("home/reviews/", product_views.home_reviews, name="home_reviews"),

    path("categories/", cart_views.category_list, name="category_list"),

    path("cart/", cart_views.cart_list, name="cart_list"),
    path("cart/add/", cart_views.cart_add, name="cart_add"),
    path("cart/<int:item_id>/", cart_views.cart_item_detail, name="cart_item_detail"),

    path("wishlist/", cart_views.wishlist_list, name="wishlist_list"),
    path("wishlist/<int:product_id>/", cart_views.wishlist_toggle, name="wishlist_toggle"),

    path("compare/", cart_views.compare_list, name="compare_list"),
    path("compare/<int:product_id>/", cart_views.compare_toggle, name="compare_toggle"),

    path("orders/", cart_views.order_create, name="order_create"),
    path("orders/list/", cart_views.order_list, name="order_list"),
    path("orders/<int:order_id>/", cart_views.order_detail, name="order_detail"),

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
