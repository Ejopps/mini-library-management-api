"""
BORROWINGS URL PATTERNS
File: borrowings/urls.py
"""

from django.urls import path
from .views import BorrowBookView, ReturnBookView, MyBorrowsView

urlpatterns = [
    # POST — Borrow a specific book by its ID
    path('borrow/<int:book_id>/', BorrowBookView.as_view(), name='borrow-book'),

    # POST — Return a specific book by its ID
    path('return/<int:book_id>/', ReturnBookView.as_view(), name='return-book'),

    # GET — List current user's borrow history (with optional ?active=true/false filter)
    path('my-borrows/', MyBorrowsView.as_view(), name='my-borrows'),
]
