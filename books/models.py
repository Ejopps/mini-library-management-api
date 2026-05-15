"""
BOOKS MODEL
File: books/models.py

WHY: The model is the single source of truth for data structure.
Django ORM translates this Python class into a database table automatically.
"""

from django.db import models
from django.core.validators import MinValueValidator


class Book(models.Model):
    """
    Represents a physical book in the library.

    DESIGN DECISION: We track both total_copies and available_copies.
    - total_copies: Never changes unless admin edits it (how many the library owns)
    - available_copies: Changes on every borrow/return (how many are on the shelf)
    This lets us calculate how many are currently borrowed at any time:
        borrowed = total_copies - available_copies
    """

    title = models.CharField(
        max_length=255,
        help_text="Full title of the book"
    )

    author = models.CharField(
        max_length=255,
        help_text="Author's full name"
    )

    isbn = models.CharField(
        max_length=13,
        unique=True,  # WHY: ISBN is a globally unique identifier for books
        help_text="13-digit ISBN number"
    )

    description = models.TextField(
        blank=True,
        default='',
        help_text="Short description or synopsis"
    )

    total_copies = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],  # WHY: At least 1 copy must exist
        help_text="Total copies owned by the library"
    )

    available_copies = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(0)],  # WHY: Can be 0 (all borrowed)
        help_text="Copies currently available to borrow"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title']  # WHY: Default alphabetical sort on all queries

    def __str__(self):
        return f"{self.title} by {self.author} (ISBN: {self.isbn})"

    @property
    def is_available(self):
        """
        WHY: A computed property is better than a stored field here.
        available_copies > 0 means at least one copy is on the shelf.
        Using @property means no extra DB column needed.
        """
        return self.available_copies > 0

    def borrow_copy(self):
        """
        WHY: Centralizing this logic in the model prevents bugs.
        Any code that borrows a book MUST go through this method,
        ensuring we never accidentally skip the availability check.
        """
        if self.available_copies <= 0:
            raise ValueError("No copies available to borrow.")
        self.available_copies -= 1
        self.save(update_fields=['available_copies'])  # WHY: Targeted save is more efficient

    def return_copy(self):
        """
        WHY: Same principle — centralized return logic.
        We also guard against returning more copies than total (data integrity).
        """
        if self.available_copies >= self.total_copies:
            raise ValueError("All copies are already returned.")
        self.available_copies += 1
        self.save(update_fields=['available_copies'])
