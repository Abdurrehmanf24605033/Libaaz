"""
ROOT URL CONFIGURATION (libaaz/urls.py)

WHAT THIS FILE DOES:
  Maps URL paths (e.g. /store/, /cart/) to the code that handles them (views).
  When a user visits a URL, Django checks urlpatterns from top to bottom.

CONCEPTS:
  - path('', views.home, name='home'): '' = home URL, views.home = function to call.
  - path('store/', include('store.urls')): URLs starting with store/ go to store/urls.py.
  - name='home' lets us refer to this URL in templates: {% url 'home' %}
  - static(...) serves uploaded media files (e.g. /media/photos/products/...) in dev.
"""
from django.urls import path, include, re_path
from . import views
from django.conf.urls.static import static
from django.conf import settings
from django.views.static import serve


urlpatterns = [
    path('', views.home, name='home'),
    path('app/', include('libaaz.sellify_web_urls')),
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

    # Team Member public pages
    path('team/<slug:slug>/', views.team_member_detail, name='team_member_detail'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if not settings.DEBUG:
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ]

