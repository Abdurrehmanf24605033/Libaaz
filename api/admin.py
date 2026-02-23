"""
=============================================================================
API APP ADMIN (api/admin.py)
=============================================================================

CONCEPT: Django admin lets you register models so they appear in the /admin/
site. This api app does not define any models (see api/models.py), so there
is nothing to register here. Admin for Account, Product, Order, etc. lives
in their respective apps (accounts, store, orders, ...).

WHY: Each app can optionally expose its models in the admin; api is view-only
so this file stays empty.
"""
from django.contrib import admin

# No models in api app to register.
