# Libaaz Project – Complete Guide (Concepts, Logic, Workflow)

This guide explains the project for someone with no prior experience: **what each concept means**, **how the code works**, and **why we use each technology**.

---

## Part 1: Core Programming Concepts

### What is “return”?

In Python, **`return`** is a keyword used inside a **function**. It does two things:

1. **Sends a value back** to whoever called the function.
2. **Stops the function** at that line (nothing after `return` runs).

**Example:**

```python
def full_name(first, last):
    result = first + " " + last
    return result   # This sends "John Doe" back to the caller and exits the function

# When we call it:
name = full_name("John", "Doe")   # name becomes "John Doe"
```

In Django **views**, we often **return** an **HttpResponse** or the result of **render()**. That is the “answer” the server sends back to the browser (HTML page, redirect, or error).

---

### What is a “request”?

A **request** is the message the **browser** (or mobile app) sends to the **server** when you open a URL, submit a form, or click a link. It includes:

- **URL** (e.g. `/store/`)
- **Method** (GET = “give me a page”, POST = “here is form data”)
- **Headers** (browser type, cookies, etc.)
- **Body** (for POST: form data, JSON, etc.)

In Django, every **view** receives `request` as the first argument. We use it to know what the user asked for and how to respond.

---

### What is a “view”?

A **view** is a **Python function** (or class) that:

1. Receives the **request**
2. Does **logic** (e.g. load products from the database)
3. **Returns** a response (HTML page, JSON, or redirect)

So: **URL → view → response**. The view is the “brain” behind each page or API endpoint.

---

### What is a “model”?

A **model** is a Python class that describes **one kind of data** stored in the database (e.g. User, Product, Order). Each **attribute** (e.g. `product_name`, `price`) is a **column** in a table.

- **Why use models?** So we don’t write raw SQL. We use Python: `Product.objects.filter(is_available=True)` and Django turns it into database queries.

---

### What is a “template”?

A **template** is an **HTML file** with placeholders (e.g. `{{ product.name }}`). The view passes **data** (context), and Django fills the placeholders and returns the final HTML to the browser.

---

### What is a “URL pattern”?

A **URL pattern** links a **URL path** (e.g. `/store/`) to a **view**. So when a user visits that path, Django calls the right view.

---

## Part 2: Request Flow (Workflow)

When someone visits `https://yoursite.com/store/`:

1. **Browser** sends an HTTP **request** to the server.
2. **Django** receives it and looks at the path: `/store/`.
3. **URL configuration** (`libaaz/urls.py` → `store/urls.py`) matches `/store/` to a **view**.
4. **View** runs: loads products from the **database** (using **models**), maybe uses **templates**.
5. **View returns** a response (e.g. `render(request, 'store.html', context)`).
6. **Django** sends that response (HTML) back to the **browser**.
7. **Browser** displays the page.

So: **Request → URL routing → View → Model (database) → Template → Response**.

---

## Part 3: Technology Stack (What & Why)

| Technology | What it is | Why we use it |
|------------|------------|----------------|
| **Django** | Web framework (Python) | Handles URLs, views, models, templates, admin, security. |
| **Python** | Programming language | Language in which the whole backend is written. |
| **SQLite / PostgreSQL** | Database | Stores users, products, orders, etc. SQLite for local dev, PostgreSQL for production. |
| **Django REST Framework (DRF)** | Library for APIs | Builds REST APIs (JSON) for the website and mobile app. |
| **JWT (SimpleJWT)** | Token-based auth | Mobile app sends a token in the request; server knows who the user is without cookies. |
| **Stripe** | Payment provider | Handles card payments and sends webhooks when payment succeeds. |
| **Gunicorn** | WSGI server | Runs Django in production (not the dev server). |
| **WhiteNoise** | Static file server | Serves CSS/JS/images in production without Nginx. |
| **python-decouple** | Config helper | Reads settings from `.env` so we don’t put secrets in code. |
| **CORS (django-cors-headers)** | Cross-origin requests | Allows the mobile app (different domain) to call our API. |

---

## Part 4: Project Structure (High Level)

```
Libaaz/
├── libaaz/           # Project config (Django “container”)
│   ├── settings.py   # All settings: DB, apps, security, API
│   ├── urls.py       # Root URL routing (includes other apps)
│   ├── wsgi.py       # Entry point for production server
│   └── views.py      # Home page, wishlist, compare (main site)
├── manage.py         # Command-line tool (runserver, migrate, etc.)
├── accounts/         # Users, login, registration, profiles
├── category/         # Product categories (e.g. Men, Women)
├── store/            # Products, variations, wishlist, compare, reviews
├── carts/            # Shopping cart (cart + cart items)
├── orders/           # Orders, payments, checkout, order status
├── payments/         # Stripe payment flow (front-end steps)
├── dashboard/        # Admin panel (sellers, warehouse, delivery)
├── api/              # REST API for mobile / front-end
│   └── v1/           # API version 1 (products, cart, orders, auth)
├── core/             # Shared: coupons, settings, notifications, audit
├── templates/        # HTML templates (shared + app-specific)
├── static/           # CSS, JS, images (static assets)
└── media/            # User uploads (product images, etc.)
```

---

## Part 5: File-by-File Explanation

### `manage.py`

- **What it is:** Entry point for Django **commands** (e.g. `python manage.py runserver`, `migrate`, `createsuperuser`).
- **Logic:**
  - Sets `DJANGO_SETTINGS_MODULE` so Django knows which settings file to use (`libaaz.settings`).
  - Imports Django’s `execute_from_command_line` and passes `sys.argv` (the command you typed).
- **Why:** So we can run the project and admin commands from the terminal.

---

### `libaaz/settings.py`

- **What it is:** Single place for all **configuration**: database, apps, security, API, email, Stripe, etc.
- **Concepts used:**
  - **SECRET_KEY:** Used to sign sessions and cookies; must be secret.
  - **DEBUG:** If `True`, errors show full stack traces; must be `False` in production.
  - **ALLOWED_HOSTS:** List of domains this app is allowed to serve (security).
  - **INSTALLED_APPS:** List of Django apps (our apps + Django’s + third-party).
  - **MIDDLEWARE:** Code that runs on every request (security, sessions, CORS, etc.).
  - **DATABASES:** How to connect to SQLite or PostgreSQL (including `DATABASE_URL` for Render).
  - **AUTH_USER_MODEL:** Tells Django to use our custom user model (`accounts.Account`).
  - **STATIC/MEDIA:** Where CSS/JS and user uploads are stored and served.
  - **REST_FRAMEWORK / SIMPLE_JWT:** API authentication (JWT) and default behaviour.

---

### `libaaz/urls.py`

- **What it is:** **Root URL configuration**: maps URL paths to apps or views.
- **Logic:**
  - `path('', views.home)` → home page.
  - `path('store/', include('store.urls'))` → all `/store/...` URLs are handled by `store/urls.py`.
  - Same idea for `cart/`, `accounts/`, `orders/`, `dashboard/`, `api/`, `payments/`.
  - `static(...)` serves media files in development.
- **Why:** One place to see how the whole site is routed.

---

### `libaaz/views.py`

- **What it is:** Views for the **main site**: home page, wishlist, compare.
- **Concepts:**
  - **request:** Incoming HTTP request.
  - **render(request, template, context):** Renders an HTML template with data and **returns** an HttpResponse.
  - **redirect:** Returns a response that tells the browser to go to another URL.
  - **login_required:** Decorator that redirects to login if the user is not logged in.
- **Logic (e.g. home):** Load products (and optionally categories, reviews, new arrivals, popular), paginate, pass them to the template as **context**, then **return** `render(...)`.

---

### `accounts/models.py`

- **What it is:** **User** and **profile** models.
- **Account:** Custom user (email, name, role: customer/seller/warehouse/admin). Uses Django’s `AbstractBaseUser` and a custom **manager** (`MyAccountManager`) to create normal users and superusers.
- **UserProfile:** One-to-one with Account; stores address, profile picture, city, state, country.
- **return in models:** Methods like `full_name()` and `__str__()` **return** a string so we can display the user nicely in admin and templates.

---

### `store/models.py`

- **What it is:** **Product**, **Variation** (size/color), **ReviewRating**, **ProductGallery**, **Wishlist**, **Compare**, **Deal**, **HeroSliderProduct**.
- **Product:** name, slug, price, stock, category, images, `low_stock_threshold` for alerts.
- **Variation:** Belongs to a product; e.g. color red, size M.
- **Why:** Defines what we can sell and how we display it.

---

### `carts/models.py`

- **Cart:** Identified by `cart_id` (for guests) or user.
- **CartItem:** One row per product (and optional variations) in the cart; has `quantity` and `sub_total()`.
- **Why:** Represents “shopping cart” before checkout.

---

### `orders/models.py`

- **Payment:** Record of a payment (Stripe ID, method, amount, status).
- **Order:** Customer info, address, total, tax, status (New → Accepted → Completed → Delivered or Cancelled), tracking number.
- **OrderProduct:** One row per product in an order (quantity, price at time of order).
- **Why:** Represents a placed order and its payment.

---

### `orders/views.py`

- **What it is:** Checkout, place order, order complete, order history, bank transfer confirmation, order status API.
- **Logic:** Get cart, validate, create Order + OrderProduct, create Payment, clear cart, send to payment or order-complete page. **return** is always an HttpResponse (e.g. `render`, `redirect`, or `JsonResponse` for API).

---

### `api/` and `api/v1/`

- **What it is:** **REST API** for mobile app or any client: products, cart, orders, auth (JWT).
- **Concepts:** **Serializers** turn models into JSON. **ViewSets** or **APIView** handle GET/POST etc. **JWT** tokens in the `Authorization` header identify the user.
- **Why:** So the mobile app can use the same data (products, cart, orders) without loading HTML pages.

---

### `dashboard/`

- **What it is:** Custom **admin** for sellers/warehouse/admins: orders, products, delivery, low stock, analytics.
- **Why:** Separate from Django’s default admin; role-based access.

---

### `payments/`

- **What it is:** Stripe payment flow (create payment intent, confirm, webhook when payment succeeds).
- **Why:** To charge cards and then finalize the order when Stripe confirms payment.

---

### `core/`

- **What it is:** Shared logic: **notifications** (email), **audit** (activity log), **coupons**, **site settings**.
- **Why:** Reusable across orders, dashboard, and API.

---

## Part 6: “return” in Different Places

| Where | What we return | Meaning |
|-------|----------------|--------|
| **View** | `render(request, 'page.html', context)` | “Send this HTML page to the browser.” |
| **View** | `redirect('url_name')` | “Tell the browser to go to this URL.” |
| **View** | `JsonResponse({...})` | “Send this JSON (for API).” |
| **Model method** | `return self.first_name` | “When someone uses this object as string or in template, show this.” |
| **Model method** | `return f'{self.first_name} {self.last_name}'` | “Full name for display.” |
| **API view** | `return ApiResponse.success(data)` | “Send a success JSON envelope to the client.” |

---

## Part 7: Summary

- **Django** handles: URLs → **views** → **models** (database) → **templates** (HTML) → **response**.
- **return** in a view = what we send back to the browser (page, redirect, or JSON).
- **return** in a model method = value we give back to the caller (e.g. for display).
- **Libaaz** is an e-commerce site: **accounts**, **store** (products), **carts**, **orders**, **payments** (Stripe), **dashboard** (admin), **api** (for mobile).

For **line-by-line comments** in key files, see the commented versions of `manage.py`, `libaaz/urls.py`, and `libaaz/settings.py` in the repo.

---

## Order → Admin flow

For a **detailed explanation of how a customer order reaches the admin** (checkout, place order, payment, dashboard), see **[ORDER_TO_ADMIN_FLOW.md](ORDER_TO_ADMIN_FLOW.md)**. It covers which files create the order, where `is_ordered` is set, who calls `_finalize_order`, and how the dashboard orders list and detail work.
