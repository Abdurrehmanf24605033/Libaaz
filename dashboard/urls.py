from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.index, name="index"),
    path("dashboard/green/", views.dashboard_green, name="dashboard_green"),
    path("dashboard/products/", views.dashboard_products, name="dashboard_products"),
    path("dashboard/categories/", views.dashboard_categories, name="dashboard_categories"),
    path("dashboard/orders/", views.dashboard_orders, name="dashboard_orders"),
    path("orders/", views.orders_list, name="orders"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
    path("orders/<int:order_id>/edit/", views.order_edit, name="order_edit"),
    path("orders/scan-delivery/", views.scan_delivery, name="scan_delivery"),
    path("calendar/", views.calendar_page, name="calendar"),
    path("delivery/", views.delivery_list, name="delivery_list"),
    path("delivery/create/", views.delivery_create, name="delivery_create"),
    path("delivery/<int:boy_id>/edit/", views.delivery_edit, name="delivery_edit"),
    path("delivery/<int:boy_id>/delete/", views.delivery_delete, name="delivery_delete"),

    path("products/", views.products_list, name="products"),
    path("products/create/", views.product_create, name="product_create"),
    path("products/<int:product_id>/edit/", views.product_edit, name="product_edit"),
    path("products/<int:product_id>/delete/", views.product_delete, name="product_delete"),

    path("categories/", views.categories_list, name="categories"),
    path("categories/create/", views.category_create, name="category_create"),
    path("categories/<int:category_id>/edit/", views.category_edit, name="category_edit"),
    path("categories/<int:category_id>/delete/", views.category_delete, name="category_delete"),

    path("users/", views.users_list, name="users"),
    path("users/<int:user_id>/edit/", views.user_edit, name="user_edit"),

    path("reviews/", views.reviews_list, name="reviews"),
    path("reviews/<int:review_id>/approve/", views.review_approve, name="review_approve"),
    path("reviews/<int:review_id>/reject/", views.review_reject, name="review_reject"),

    path("coupons/", views.coupons_list, name="coupons"),
    path("coupons/create/", views.coupon_create, name="coupon_create"),
    path("coupons/<int:coupon_id>/edit/", views.coupon_edit, name="coupon_edit"),
    path("coupons/<int:coupon_id>/delete/", views.coupon_delete, name="coupon_delete"),

    path("hero-slider/", views.hero_slider_list, name="hero_slider_list"),
    path("hero-slider/add/", views.hero_slider_add, name="hero_slider_add"),
    path("hero-slider/<int:item_id>/edit/", views.hero_slider_edit, name="hero_slider_edit"),
    path("hero-slider/<int:item_id>/remove/", views.hero_slider_remove, name="hero_slider_remove"),
    path("hero-slider/reorder/", views.hero_slider_reorder, name="hero_slider_reorder"),

    path("cart/", views.cart_overview, name="cart_overview"),
    path("wishlist/", views.wishlist_overview, name="wishlist_overview"),
    path("wishlist/<int:item_id>/remove/", views.wishlist_remove_admin, name="wishlist_remove_admin"),

    path("reports/sales/", views.reports_sales, name="reports_sales"),
    path("reports/products/", views.reports_products, name="reports_products"),
    path("reports/orders/", views.reports_orders, name="reports_orders"),

    path("settings/general/", views.settings_general, name="settings_general"),
    path("settings/store/", views.settings_store, name="settings_store"),
    path("settings/payment/", views.settings_payment, name="settings_payment"),
    path("settings/shipping/", views.settings_shipping, name="settings_shipping"),
    path("settings/notifications/", views.settings_notifications, name="settings_notifications"),

    path("support/", views.support, name="support"),
    path("roles/", views.roles, name="roles"),

    path("tables/<str:entity>/<str:style>/", views.tables_display, name="tables_display"),

    path("analytics/data/", views.analytics_data, name="analytics_data"),

    # Team Members
    path("team/", views.team_members_list, name="team_members"),
    path("team/create/", views.team_member_create, name="team_member_create"),
    path("team/<int:member_id>/edit/", views.team_member_edit, name="team_member_edit"),
    path("team/<int:member_id>/delete/", views.team_member_delete, name="team_member_delete"),

    # Mega Sales
    path("mega-sales/", views.mega_sales_list, name="mega_sales"),
    path("mega-sales/create/", views.mega_sale_create, name="mega_sale_create"),
    path("mega-sales/<int:sale_id>/edit/", views.mega_sale_edit, name="mega_sale_edit"),
    path("mega-sales/<int:sale_id>/delete/", views.mega_sale_delete, name="mega_sale_delete"),
]
