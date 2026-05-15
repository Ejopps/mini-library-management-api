"""
BORROWINGS ADMIN
File: borrowings/admin.py
"""

from django.contrib import admin
from .models import BorrowRecord


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    """
    Admin panel for borrow records.
    WHY list_select_related: Prevents N+1 queries in the admin list view.
    """
    list_display = (
        'id', 'user', 'book', 'borrowed_at',
        'returned_at', 'status_display', 'duration_days'
    )
    list_filter = ('returned_at', 'borrowed_at')
    search_fields = ('user__username', 'book__title', 'book__isbn')
    readonly_fields = ('borrowed_at',)
    list_select_related = ('user', 'book')  # WHY: Prevents N+1 queries

    def status_display(self, obj):
        return "🔴 Active" if obj.is_active else "🟢 Returned"
    status_display.short_description = "Status"

    def get_queryset(self, request):
        """
        WHY: Admin users should see ALL borrow records across all users.
        This is intentionally different from the API's MyBorrowsView.
        """
        return super().get_queryset(request).select_related('user', 'book')
