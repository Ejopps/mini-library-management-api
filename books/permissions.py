"""
BOOKS PERMISSIONS
File: books/permissions.py

WHY: DRF has built-in permissions (IsAuthenticated, IsAdminUser), but we need
a custom one: "Read is allowed for all authenticated users, but write operations
(POST, PUT, PATCH, DELETE) are restricted to admin users only."

This is called "Object-Level Permission" combined with "Action-Level Permission".
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrReadOnly(BasePermission):
    """
    Custom permission:
    - GET, HEAD, OPTIONS → allowed for ANY authenticated user
    - POST, PUT, PATCH, DELETE → allowed ONLY for admin (is_staff=True) users

    WHY SAFE_METHODS: DRF defines SAFE_METHODS = ('GET', 'HEAD', 'OPTIONS')
    These methods don't modify data, so they're "safe" to allow broadly.
    """

    def has_permission(self, request, view):
        # Allow read-only operations for all authenticated users
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)

        # For write operations, user must be admin (is_staff=True)
        return bool(request.user and request.user.is_staff)
