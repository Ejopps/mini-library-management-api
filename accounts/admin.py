"""
ACCOUNTS ADMIN
File: accounts/admin.py

WHY: Django's built-in User model is already registered with admin
via django.contrib.auth. We just leave this as-is unless we add
a custom User model later.
"""

from django.contrib import admin
# User admin is already handled by django.contrib.auth
