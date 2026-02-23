"""
Role-based permission classes for Libaaz API v1.
Blueprint Section 6: User Roles and Permissions.
"""
from rest_framework.permissions import BasePermission


class IsCustomer(BasePermission):
    """Only customers (and above) can access."""
    message = "Customer access required."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        from accounts.models import Account
        return request.user.role in (Account.Role.CUSTOMER, Account.Role.SELLER, Account.Role.WAREHOUSE, Account.Role.ADMIN)


class IsSeller(BasePermission):
    """Sellers, warehouse, and admins can access."""
    message = "Seller or higher access required."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        from accounts.models import Account
        return request.user.role in (Account.Role.SELLER, Account.Role.WAREHOUSE, Account.Role.ADMIN)


class IsWarehouseStaff(BasePermission):
    """Warehouse staff and admins can access."""
    message = "Warehouse or admin access required."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        from accounts.models import Account
        return request.user.role in (Account.Role.WAREHOUSE, Account.Role.ADMIN)


class IsDashboardAdmin(BasePermission):
    """Dashboard admins only (admin role or superadmin)."""
    message = "Admin access required."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_dashboard_admin
