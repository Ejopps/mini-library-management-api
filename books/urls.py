"""
BOOKS URL PATTERNS
File: books/urls.py

WHY DefaultRouter: When using a ViewSet, we use a Router instead of
manually defining each URL. The router auto-generates all 5 REST endpoints
from a single line of code.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BookViewSet

# WHY: The router maps the ViewSet to URLs automatically:
# GET    /books/        → BookViewSet.list
# POST   /books/        → BookViewSet.create
# GET    /books/{id}/   → BookViewSet.retrieve
# PUT    /books/{id}/   → BookViewSet.update
# PATCH  /books/{id}/   → BookViewSet.partial_update
# DELETE /books/{id}/   → BookViewSet.destroy
router = DefaultRouter()
router.register(r'books', BookViewSet, basename='book')

urlpatterns = [
    path('', include(router.urls)),
]
