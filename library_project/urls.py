"""
ROOT URL CONFIGURATION
File: library_project/urls.py

WHY: This is the entry point for ALL HTTP requests.
Django reads this file to route requests to the correct app.
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Django's built-in admin portal — available at /admin/
    path('admin/', admin.site.urls),

    # Accounts app — handles registration & login
    # WHY: Prefix with 'api/' to follow REST API conventions
    path('api/', include('accounts.urls')),

    # Books app — CRUD for books
    path('api/', include('books.urls')),

    # Borrowings app — borrow, return, history
    path('api/', include('borrowings.urls')),
]
