"""
BORROWINGS MODEL
File: borrowings/models.py

WHY: This is the most important model — it's the join table between
Users and Books, tracking the entire lifecycle of each borrow event.
"""

from django.db import models
from django.contrib.auth.models import User
from books.models import Book


class BorrowRecord(models.Model):
    """
    Records a single borrow event: one user borrowing one book copy.

    RELATIONSHIP DESIGN:
    - ForeignKey to User: One user can have many borrow records
    - ForeignKey to Book: One book can have many borrow records
    - Together they form a "Many-to-Many with extra fields" pattern
      (we use explicit through-table instead of ManyToManyField because
       we need the borrowed_at and returned_at timestamps)

    STATUS LOGIC:
    - returned_at IS NULL → book is currently borrowed
    - returned_at IS NOT NULL → book has been returned
    This is simpler and more efficient than storing a separate status field.
    """

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,   # WHY: If user is deleted, their borrow history goes too
        related_name='borrow_records'
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,   # WHY: PROTECT prevents deleting a book with borrow history
        related_name='borrow_records'
    )

    borrowed_at = models.DateTimeField(
        auto_now_add=True,          # WHY: Set automatically when record is created
        help_text="When the book was borrowed"
    )

    returned_at = models.DateTimeField(
        null=True,
        blank=True,                 # WHY: NULL means it hasn't been returned yet
        help_text="When the book was returned (null = still borrowed)"
    )

    due_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Expected return date (optional but good for production)"
    )

    class Meta:
        ordering = ['-borrowed_at']  # Newest borrows first

    def __str__(self):
        status = "returned" if self.returned_at else "active"
        return f"{self.user.username} → {self.book.title} [{status}]"

    @property
    def is_active(self):
        """
        WHY: A clean, readable way to check if a book is still borrowed.
        Used in serializers and views instead of repeating the null check.
        """
        return self.returned_at is None

    @property
    def duration_days(self):
        """
        WHY: Useful for tracking overdue books.
        In production, you'd compare this against due_date.
        """
        from django.utils import timezone
        end = self.returned_at or timezone.now()
        return (end - self.borrowed_at).days
