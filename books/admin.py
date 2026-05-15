"""
BOOKS ADMIN
File: books/admin.py

WHY: Registering models with admin gives us a full CRUD interface in
Django's admin portal (/admin/) with zero extra code. We customize it
to make it more useful.
"""

from django.contrib import admin
from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """
    Customized admin view for books.

    WHY list_display: Shows these columns in the books list table.
    WHY list_filter: Adds a sidebar filter panel for quick filtering.
    WHY search_fields: Adds a search box at the top.
    WHY readonly_fields: Prevents accidental edits to auto-managed fields.
    """

    list_display = (
        'title', 'author', 'isbn',
        'total_copies', 'available_copies', 'is_available_display', 'created_at'
    )
    list_filter = ('author', 'created_at')
    search_fields = ('title', 'author', 'isbn')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Book Information', {
            'fields': ('title', 'author', 'isbn', 'description')
        }),
        ('Inventory', {
            'fields': ('total_copies', 'available_copies'),
            'description': 'Note: available_copies updates automatically on borrow/return.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)  # WHY: Collapsible section for cleanliness
        }),
    )

    def is_available_display(self, obj):
        """
        WHY: Admin list columns must be callables or field names.
        We wrap the @property to make it show as a nicely formatted column.
        """
        return "✅ Available" if obj.is_available else "❌ Out of Stock"

    is_available_display.short_description = "Availability"
