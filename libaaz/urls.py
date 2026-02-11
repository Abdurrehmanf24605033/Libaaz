"""greatkart URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path, include
from . import views
from django.conf.urls.static import static
from django.conf import settings


urlpatterns = [
    path('', views.home, name='home'),
    path('store/', include('store.urls')),
    # NOTE: We do NOT use Django admin at all.
    # cart/ routes to the real `carts` app.
    path('cart/', include('carts.urls')),
    path('accounts/', include('accounts.urls')),
    
    # Wishlist
    path('wishlist/', views.wishlist_page, name='wishlist_page'),
    path('wishlist/add/<int:product_id>/', views.wishlist_add, name='wishlist_add'),
    path('wishlist/remove/<int:product_id>/', views.wishlist_remove, name='wishlist_remove'),

    # Compare
    path('compare/', views.compare_page, name='compare_page'),
    path('compare/add/<int:product_id>/', views.compare_add, name='compare_add'),
    path('compare/remove/<int:product_id>/', views.compare_remove, name='compare_remove'),
    path('compare/clear/', views.compare_clear, name='compare_clear'),
    path('compare/move-to-wishlist/<int:product_id>/', views.compare_move_to_wishlist, name='compare_move_to_wishlist'),
    path('orders/', include('orders.urls')),

    # DASHBOARD (custom, no /admin)
    path('dashboard/', include('dashboard.urls')),

    # API
    path('api/', include('api.urls')),
    
    # Payments
    path('payments/', include('payments.urls')),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

