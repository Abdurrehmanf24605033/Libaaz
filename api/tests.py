"""
=============================================================================
API APP TESTS (api/tests.py)
=============================================================================

CONCEPT: Django discovers test cases in tests.py (or in a tests/ package).
Tests here would typically call the API endpoints (e.g. via DRF's APIClient)
and assert on status codes and response data. This file is a placeholder;
actual API tests can be added here or in api/tests/ as separate modules
(e.g. test_views.py, test_cart_views.py, test_admin_views.py).

WHY: Tests ensure the API contract (URLs, request/response shape, permissions)
remains correct when code changes.
"""
from django.test import TestCase

# Add API tests here, e.g.:
# - health returns 200 and {"status": "ok"}
# - register with valid data returns 201 and creates inactive user
# - cart_add without X-Cart-Id for anonymous returns 400
# - order_list without auth returns 401
# - admin_* endpoints return 403 for non-staff users
