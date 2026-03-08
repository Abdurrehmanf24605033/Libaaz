"""
Sellify Web App URL patterns — all under /app/
"""
from django.urls import path
from . import sellify_web_views as views

urlpatterns = [
    path("", views.sellify_app_home, name="sellify_app_home"),
    path("product/<int:id>/", views.sellify_product_detail, name="sellify_product_detail"),
    path("product/<int:product_id>/review/", views.sellify_submit_review, name="sellify_submit_review"),
    path("cart/", views.sellify_cart, name="sellify_cart"),
    path("wishlist/", views.sellify_wishlist, name="sellify_wishlist"),
    path("wishlist/add/<int:product_id>/", views.sellify_wishlist_add, name="sellify_wishlist_add"),
    path("wishlist/remove/<int:product_id>/", views.sellify_wishlist_remove, name="sellify_wishlist_remove"),
    path("compare/", views.sellify_compare, name="sellify_compare"),
    path("compare/add/<int:product_id>/", views.sellify_compare_add, name="sellify_compare_add"),
    path("compare/remove/<int:product_id>/", views.sellify_compare_remove, name="sellify_compare_remove"),
    path("compare/clear/", views.sellify_compare_clear, name="sellify_compare_clear"),
    path("checkout/", views.sellify_checkout, name="sellify_checkout"),
    path("orders/", views.sellify_orders, name="sellify_orders"),
    path("orders/<int:id>/", views.sellify_order_detail, name="sellify_order_detail"),
    path("account/", views.sellify_account, name="sellify_account"),
    path("logout/", views.sellify_logout, name="sellify_logout"),
    path("login/", views.sellify_login, name="sellify_login"),
    path("register/", views.sellify_register, name="sellify_register"),
]
