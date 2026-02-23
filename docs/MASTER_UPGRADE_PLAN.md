# Libaaz – Full-System Upgrade Blueprint

> Step-by-step implementation plan for transforming Libaaz into an API-first, production-ready fashion commerce platform.

---

## Implementation Summary (Phases 1–6 Complete)

| Phase | Status | Key Deliverables |
|-------|--------|------------------|
| 1 | ✅ | API v1 (`/api/v1/`), unified error format, JWT config, throttling |
| 2 | ✅ | WAREHOUSE role, IsDashboardAdmin/IsSeller/IsWarehouse permissions |
| 3 | ✅ | Inventory automation, low_stock_threshold, cancellation stock release |
| 4 | ✅ | Stripe webhook full order finalization |
| 5 | ✅ | Notifications, low-stock alerts, tracking_number, analytics PDF/Excel |
| 6 | ✅ | CORS, ActivityLog, audit trail, env config |

**New files:** `api/core/`, `api/v1/`, `store/services/inventory.py`, `orders/signals.py`, `core/notifications.py`, `core/audit.py`, `api/analytics_views.py`  
**New endpoints:** `admin/low-stock/`, `admin/analytics/sales/`, `admin/analytics/export/pdf/`, `admin/analytics/export/excel/`

---

## Current State

| Component | Status | Notes |
|-----------|--------|-------|
| API (DRF) | ✅ Exists | `/api/` endpoints for products, cart, orders, auth |
| JWT Auth | ✅ Exists | SimpleJWT for mobile app |
| User Roles | ⚠️ Partial | `customer`, `seller`, `admin` in Account model; no permission system |
| Products | ✅ Exists | Product, Variation, ProductGallery |
| Inventory | ⚠️ Basic | `stock` field on Product; no automation or alerts |
| Orders | ✅ Exists | Order, OrderProduct, Payment; basic status flow |
| Payments | ⚠️ Partial | Stripe setup; webhook verification needed |
| Notifications | ❌ Missing | No email/SMS/notification system |
| Shipping | ❌ Missing | No logistics integration |
| Analytics | ⚠️ Basic | Dashboard stats; no exportable reports |

---

## Implementation Phases

### Phase 1: API Versioning, Structure & Auth Foundation ✅
- [x] API versioning (`/api/v1/`)
- [x] Unified response format (success/error envelope)
- [x] JWT config (access + refresh, expiry)
- [x] Permission classes (AllowAny, IsAuthenticated, IsAdminUser)
- [ ] Throttling / rate limiting per endpoint

### Phase 2: User Roles & Permissions
- [ ] Django permissions for `admin`, `seller`, `warehouse`, `customer`
- [ ] Custom permission classes (IsSeller, IsWarehouseStaff)
- [ ] Role-based API access control

### Phase 3: Product & Inventory Engine ✅
- [x] Product variants (size, color) – Variation model already exists
- [x] Inventory automation: stock decrease on order placement, increase on cancellation
- [x] Low-stock threshold (Product.low_stock_threshold) + get_low_stock_products() service
- [ ] Low-stock alert notifications (email)
- [ ] Cloud storage (S3) for product images

### Phase 4: Order Lifecycle & Payment Webhooks ✅
- [x] Full order status flow (New → Accepted → Completed → Delivered / Cancelled)
- [x] Stripe webhook properly finalizes order (PaymentIntent succeeded) with stock + cart
- [x] Payment confirmation → order status update via _finalize_order
- [ ] Order status change audit log (future)

### Phase 5: Notifications, Shipping, Analytics ✅
- [x] Notification service (`core/notifications.py`): email, SMS stub, NotificationLog
- [x] Order confirmation email via `notify_order_confirmation`
- [x] Order status update email when admin changes status
- [x] Low-stock alerts (email to admins when stock ≤ threshold)
- [x] Order.tracking_number for courier tracking
- [x] Analytics APIs: sales report, PDF export, Excel export

### Phase 6: Security, Performance, Deployment ✅
- [x] CORS: `CORS_ALLOWED_ORIGINS` env var for production
- [x] Activity logging (`core/audit.log_activity`) + ActivityLog model
- [x] Order edit audit trail in dashboard
- [x] DJANGO_ENV, .env-sample updated

---

## API Design Conventions

### Versioning
- All APIs under `/api/v1/`
- Future: `/api/v2/` for breaking changes

### Response Format
```json
{
  "success": true,
  "data": { ... },
  "message": "Optional human message"
}
```

Error:
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human message",
    "details": { "field": ["error"] }
  }
}
```

### Authentication
- Header: `Authorization: Bearer <access_token>`
- Refresh: `POST /api/v1/auth/token/refresh/` with `{ "refresh": "<token>" }`

---

## File Structure (Target)

```
api/
├── v1/
│   ├── __init__.py
│   ├── urls.py           # /api/v1/...
│   ├── views/
│   │   ├── auth.py
│   │   ├── products.py
│   │   ├── cart.py
│   │   ├── orders.py
│   │   └── admin.py
│   ├── serializers/
│   └── permissions.py
├── core/
│   ├── response.py       # ApiResponse helper
│   └── exceptions.py     # Custom exception handlers
└── urls.py               # Routes to v1, v2, etc.
```
