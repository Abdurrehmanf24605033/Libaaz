# Libaaz – File-by-File Index

Each important file and what it does. For concepts (return, request, view, model), see [PROJECT_GUIDE.md](PROJECT_GUIDE.md).

---

## Project root

| File | Purpose |
|------|--------|
| **manage.py** | Entry point for Django commands: `runserver`, `migrate`, `createsuperuser`. Sets `DJANGO_SETTINGS_MODULE` and calls Django’s CLI. |
| **requirements.txt** | List of Python packages (Django, DRF, Stripe, etc.). Install with `pip install -r requirements.txt`. |
| **build.sh** | Script run on Render (or similar) to install deps, run migrations, collect static files. |
| **render.yaml** | Render.com blueprint: defines web service and PostgreSQL database for one-click deploy. |
| **.env** | Local secrets (not in git): SECRET_KEY, DEBUG, database URL, Stripe keys. Copy from .env-sample. |

---

## libaaz/ (project config)

| File | Purpose |
|------|--------|
| **libaaz/settings.py** | All configuration: database, INSTALLED_APPS, MIDDLEWARE, static/media, email, Stripe, REST_FRAMEWORK, JWT, CORS, security. |
| **libaaz/urls.py** | Root URL routing: maps `/`, `/store/`, `/cart/`, `/accounts/`, `/orders/`, `/dashboard/`, `/api/`, `/payments/` to the right app or view. |
| **libaaz/views.py** | Views for home page, wishlist (page, add, remove), compare (page, add, remove, clear, move to wishlist). |
| **libaaz/wsgi.py** | WSGI entry point for production servers (Gunicorn). Exposes `application` for the server to call. |
| **libaaz/asgi.py** | ASGI entry point (for async; not used by default). |
| **libaaz/middleware.py** | Custom middleware (e.g. cache headers). Runs on every request. |

---

## accounts/

| File | Purpose |
|------|--------|
| **accounts/models.py** | Account (custom user: email, name, role), UserProfile (address, picture). MyAccountManager creates users and superusers. |
| **accounts/views.py** | Register, login, logout, dashboard, edit profile, change password. |
| **accounts/urls.py** | URL patterns for accounts (register, login, logout, dashboard, etc.). |
| **accounts/forms.py** | Forms for registration and profile editing (validation and fields). |
| **accounts/admin.py** | Registers Account, UserProfile in Django admin (if used). |

---

## category/

| File | Purpose |
|------|--------|
| **category/models.py** | Category model (name, slug, description) for product categories. |
| **category/views.py** | View that lists products by category. |
| **category/urls.py** | URL patterns for category (e.g. store/category/slug). |
| **category/context_processors.py** | Injects categories into every template (e.g. for menu). |

---

## store/

| File | Purpose |
|------|--------|
| **store/models.py** | Product, Variation (size/color), ReviewRating, ProductGallery, Wishlist, Compare, Deal, HeroSliderProduct. |
| **store/views.py** | Store listing, product detail, search, submit review; uses pagination. |
| **store/urls.py** | URLs for store, product detail, search. |
| **store/forms.py** | Form for review submission. |
| **store/context_processors.py** | Injects wishlist count and compare count into templates. |
| **store/services/inventory.py** | Reserve/release stock for orders; low-stock checks. |
| **store/admin.py** | Registers store models in admin. |

---

## carts/

| File | Purpose |
|------|--------|
| **carts/models.py** | Cart (cart_id for guest or user), CartItem (product, variations, quantity, sub_total). |
| **carts/views.py** | Add to cart, update quantity, remove item, cart page. |
| **carts/urls.py** | URL patterns for cart (add, remove, cart page). |
| **carts/context_processors.py** | Injects cart item count into templates (e.g. navbar). |

---

## orders/

| File | Purpose |
|------|--------|
| **orders/models.py** | Payment, Order (customer, address, total, status, tracking), OrderProduct (line items). |
| **orders/views.py** | Checkout, place order, order complete, order history, bank transfer confirm, order status API. |
| **orders/urls.py** | URLs for checkout, order complete, order history, status API. |
| **orders/forms.py** | Checkout form (address, etc.). |
| **orders/signals.py** | On order cancellation: release reserved stock. |
| **orders/admin.py** | Registers Order, Payment in admin. |

---

## payments/

| File | Purpose |
|------|--------|
| **payments/views.py** | Stripe: create payment intent, success/cancel pages, webhook handler (finalize order). |
| **payments/urls.py** | URLs for payment flow and webhook. |

---

## dashboard/

| File | Purpose |
|------|--------|
| **dashboard/models.py** | DeliveryBoy (for assigning orders). |
| **dashboard/views.py** | Dashboard home, orders, products, delivery, low stock, analytics, exports. |
| **dashboard/urls.py** | URLs for dashboard (role-based access). |
| **dashboard/forms.py** | Forms for order/delivery management. |

---

## api/

| File | Purpose |
|------|--------|
| **api/urls.py** | Includes api/v1/ URLs. |
| **api/v1/urls.py** | API v1 routes: auth (JWT), products, cart, orders, admin. |
| **api/v1/views/** | API views (auth, products, cart, orders, admin). |
| **api/v1/permissions.py** | Permission classes (IsSeller, IsDashboardAdmin, etc.). |
| **api/core/response.py** | ApiResponse helper (success/error JSON envelope). |
| **api/core/exceptions.py** | Custom exception handler for consistent API errors. |
| **api/serializers.py** | Convert models to JSON (products, cart, orders). |

---

## core/

| File | Purpose |
|------|--------|
| **core/models.py** | Coupon, Setting, NotificationLog, ActivityLog. |
| **core/notifications.py** | Send emails (order confirmation, status update, low-stock alert). |
| **core/audit.py** | Log actions (e.g. order status change) to ActivityLog. |
| **core/context_processors.py** | Injects site settings (e.g. map) into templates. |

---

## templates/

HTML templates. Base layout in `base.html`; app-specific in `store/`, `orders/`, `accounts/`, etc. Templates use Django template language: `{{ variable }}`, `{% for %}`, `{% url 'name' %}`.

---

## Migrations (each app’s migrations/)

Generated by Django: `python manage.py makemigrations`. They change the database schema (add/remove tables or columns). Apply with `python manage.py migrate`. Do not edit by hand unless you know what you’re doing.
