"""
=============================================================================
API APP MODELS (api/models.py)
=============================================================================

CONCEPT: Django apps can define their own models (database tables). This API
app does not define any models; it only uses models from other apps (accounts,
store, carts, orders, category, core). So this file is intentionally empty.

WHY: The api app is a "interface" layer: it exposes HTTP endpoints that read/write
data via existing models. Keeping no models here avoids duplication and keeps
business data in the domain apps (store, orders, etc.).
"""
from django.db import models

# No models in this app; we consume models from accounts, store, carts, orders, category, core.
