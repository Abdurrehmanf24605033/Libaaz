# How an Order Reaches the Admin (Checkout → Dashboard)

This document explains **exactly how** a customer placing an order and proceeding to checkout makes that order appear on the admin side: which files do what, where the logic lives, and how data flows.

---

## 1. Big picture: data flow

```
Customer (browser)                    Server (Django)                      Database
─────────────────                    ─────────────────                   ────────

1. Cart page
   "Proceed to Checkout"
        │
        ▼
2. Checkout page (form: address, payment method)
   "Place Order" (POST)
        │
        ├──────────────────────────►  orders/views.py :: place_order()
        │                                    │
        │                                    ├── Create Order row (is_ordered=False)
        │                                    ├── Set order_number (e.g. 20260221123)
        │                                    │
        │                                    ├── IF payment_method == "COD":
        │                                    │       _finalize_order()  ──► Payment + is_ordered=True
        │                                    │       + OrderProduct rows + clear cart
        │                                    │
        │                                    ├── IF payment_method == "BANK":
        │                                    │       redirect to bank instructions
        │                                    │       (later: confirm_bank_transfer → _finalize_order)
        │                                    │
        │                                    └── IF Stripe/PayPal/EasyPaisa:
        │                                            redirect to payments page
        │                                            (later: Stripe webhook or /orders/payments/ → _finalize_order)
        │
        ▼
3. Order row is in DB as soon as place_order() saves Order
        │
        ▼
4. Admin opens Dashboard → Orders
        │
        ├──────────────────────────►  dashboard/views.py :: orders_list()
        │                                    │
        │                                    └── OrderModel.objects.all().order_by('-created_at')
        │                                        (all orders: both is_ordered=False and True)
        │
        ▼
5. Admin sees the new order in the list (and can open order detail)
```

So:

- The **order appears in admin** because the **same database** is used for the website and the dashboard: the website **creates/updates** `Order` rows, and the dashboard **reads** them.
- The **Order row is created** in `place_order()` as soon as the user clicks “Place Order” and the form is valid. That row is saved with `is_ordered=False` at first.
- **When payment is “done”** (COD immediately, or bank confirm, or Stripe webhook / payments callback), `_finalize_order()` runs: it sets `order.is_ordered = True`, creates `Payment` and `OrderProduct` rows, clears the cart, and sends the confirmation email.
- The **admin orders list** deliberately uses `Order.objects.all()` (no filter on `is_ordered`) so that **every order** (including “just placed”, not yet paid) appears right away. Other dashboard pages (stats, reports) often filter `is_ordered=True` to count only finalized orders.

---

## 2. Where the logic lives (file by file)

### Step 1: User goes to checkout

| What happens | File | Where |
|--------------|------|--------|
| Checkout page URL | `carts/urls.py` | `path('checkout/', views.checkout, name='checkout')` |
| Checkout view: cart total, form, render checkout template | `carts/views.py` | `def checkout(request, ...)` |
| Checkout template | `templates/store/checkout.html` | Form posts to `place_order` |

So: **checkout** is handled by the **carts** app; the **form submits to** `place_order` in the **orders** app.

---

### Step 2: User submits “Place Order” → order is created

| What happens | File | Where |
|--------------|------|--------|
| URL for place order | `orders/urls.py` | `path('place_order/', views.place_order, name='place_order')` |
| **Create Order row** (customer, address, total, tax, etc.); **set `order_number`**; **do not** create `OrderProduct` yet | `orders/views.py` | `def place_order(request, ...)` (around lines 169–245) |
| Order saved with **`is_ordered=False`** (default on model) | `orders/models.py` | `Order.is_ordered = models.BooleanField(default=False)` |

Important logic inside `place_order()`:

- Validate form (`OrderForm`).
- If guest checkout: find or create `Account` by email so the order has a user.
- Create one **Order** object, fill fields from the form and cart totals, then `data.save()`. Then set `order_number = current_date + str(data.id)` and save again.
- So **as soon as the user clicks “Place Order” and the form is valid**, one **Order** row exists in the database with `is_ordered=False`. That is enough for the order to appear in the admin list (see below).

After that, the same function branches on **payment method**:

- **COD:** call `_finalize_order(...)` immediately (same request).
- **BANK:** redirect to bank transfer instructions; order is finalized when the user later confirms via `confirm_bank_transfer`.
- **Stripe / PayPal / EasyPaisa:** redirect to the payments page; order is finalized when Stripe webhook or the frontend calls the finalize endpoint (see below).

---

### Step 3: When payment is “done” → order is finalized

| What happens | File | Where |
|--------------|------|--------|
| **Single function** that marks order as paid, creates Payment + OrderProducts, clears cart, reduces stock, sends email | `orders/views.py` | `def _finalize_order(...)` (lines 13–74) |
| Set **`order.is_ordered = True`** | `orders/views.py` | Inside `_finalize_order`, line 32: `order.is_ordered = True` then `order.save()` |
| Create **Payment** row | `orders/views.py` | Inside `_finalize_order`, `Payment.objects.create(...)` |
| Create **OrderProduct** rows from cart items, reserve stock, clear cart | `orders/views.py` | Inside `_finalize_order`, loop over `cart_items`, create `OrderProduct`, call `reserve_stock_for_order_product`, then delete cart items |

Who calls `_finalize_order`:

| Payment path | File | Where |
|--------------|------|--------|
| COD | `orders/views.py` | `place_order()` → `_finalize_order(...)` (around line 254) |
| Bank transfer | `orders/views.py` | `confirm_bank_transfer()` → `_finalize_order(...)` (around line 352) |
| Stripe (webhook) | `payments/views.py` | `stripe_webhook()` → `_finalize_order(...)` (around lines 69–76) |
| Frontend “payment done” (e.g. PayPal/EasyPaisa button) | `orders/views.py` | `payments()` view (POST JSON with orderID, transID, etc.) → `_finalize_order(...)` (around line 85) |

So: **all payment paths** eventually call the **same** `_finalize_order()` in `orders/views.py`. That is where `is_ordered` is set to `True` and where line items (OrderProduct) are created.

---

### Step 4: Admin sees the order

| What happens | File | Where |
|--------------|------|--------|
| Dashboard “Orders” list URL | `dashboard/urls.py` | `path("orders/", views.orders_list, name="orders")` |
| **Load all orders** from DB, newest first; optional filter by status/search | `dashboard/views.py` | `def orders_list(request)` (around lines 729–798) |
| **Query that makes orders “appear”** | `dashboard/views.py` | `orders = OrderModel.objects.select_related('user').all().order_by('-created_at')` (line 737) |

Important: the comment in code says **“Show ALL orders (paid + pending) so checkout orders appear immediately”**. So:

- **No filter on `is_ordered`**: both “just placed” orders (`is_ordered=False`) and “paid” orders (`is_ordered=True`) are shown.
- The order appears as soon as **place_order** has saved the **Order** row (step 2). It does **not** wait for payment or `_finalize_order`.
- For stats (e.g. “total orders”, “revenue”), other dashboard views often use `OrderModel.objects.filter(is_ordered=True)` so only paid orders count.

Order **detail** (single order):

| What happens | File | Where |
|--------------|------|--------|
| Order detail URL | `dashboard/urls.py` | `path("orders/<int:order_id>/", views.order_detail, name="order_detail")` |
| Load one order and its **OrderProduct** rows | `dashboard/views.py` | `def order_detail(request, order_id)` (around 1219–1253) |
| Query for line items | `dashboard/views.py` | `OrderProduct.objects.filter(order=order).select_related("product").prefetch_related("variations")` |

So: the **same** `Order` and `OrderProduct` tables that the website writes to are read by the dashboard. No separate “admin orders”; it’s one database, two UIs (store + dashboard).

---

## 3. Logic in short

1. **Checkout** (carts app) shows the form; form **POST** goes to **orders.views.place_order**.
2. **place_order** (orders app) creates one **Order** row with `is_ordered=False` and sets `order_number`. Order is in the DB here → **admin can already see it** in the orders list.
3. Depending on payment method, **place_order** either:
   - calls **\_finalize_order** immediately (COD), or
   - redirects to bank/payments; later, **confirm_bank_transfer** or **Stripe webhook** or **orders.views.payments** calls **\_finalize_order**.
4. **\_finalize_order** (orders app) creates **Payment**, sets **order.is_ordered = True**, creates **OrderProduct** rows from the cart, reserves stock, clears the cart, and sends the order confirmation email.
5. **Dashboard orders list** uses **Order.objects.all()** (no `is_ordered` filter) so every order (including not-yet-paid) appears. **Dashboard order detail** uses **Order** + **OrderProduct** for that order.

So: the “logic” that makes the order appear on the admin side is simply:

- **Creating the Order row** in `orders/views.py` in `place_order()`.
- **Dashboard reading that same table** in `dashboard/views.py` in `orders_list()` (and `order_detail()` for one order).

The **flow of data** is: **Browser (checkout form) → place_order() → database (Order table) → orders_list() reads Order table → admin sees the order.**

---

## 4. Key code locations (quick reference)

| Purpose | File | Function / line |
|--------|------|------------------|
| Create Order row (first time order “exists”) | `orders/views.py` | `place_order()` — `Order()` and `data.save()` (then order_number), ~218–244 |
| Set `is_ordered = True` and create Payment + OrderProducts | `orders/views.py` | `_finalize_order()` — `order.is_ordered = True` and rest, ~13–74 |
| COD finalize | `orders/views.py` | `place_order()` → `_finalize_order(...)` ~254 |
| Bank finalize | `orders/views.py` | `confirm_bank_transfer()` → `_finalize_order(...)` ~352 |
| Stripe finalize | `payments/views.py` | `stripe_webhook()` → `_finalize_order(...)` ~69–76 |
| Frontend payment callback | `orders/views.py` | `payments()` → `_finalize_order(...)` ~85 |
| Admin orders list (query that shows orders) | `dashboard/views.py` | `orders_list()` — `OrderModel.objects...all().order_by('-created_at')` ~737 |
| Admin order detail (one order + items) | `dashboard/views.py` | `order_detail()` — `OrderModel` + `OrderProduct.objects.filter(order=order)` ~1219–1234 |

---

## 5. Summary

- **When user places order and proceeds to checkout:** they submit the checkout form to **place_order**.
- **place_order** creates an **Order** row (with `is_ordered=False`) and, for COD, also runs **\_finalize_order**; for other methods, **\_finalize_order** runs when payment is confirmed (bank confirm, Stripe webhook, or payment callback).
- **\_finalize_order** is the only place that sets **order.is_ordered = True** and creates **Payment** and **OrderProduct** rows.
- **Admin sees the order** because the dashboard view **orders_list** loads **all** orders from the same **Order** table (no filter on `is_ordered`), so the order appears as soon as it is created in **place_order**. Data flows: **checkout form → place_order → Order table → orders_list() → admin orders page.**
