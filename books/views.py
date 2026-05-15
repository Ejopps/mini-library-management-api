"""
BOOKS VIEWS
File: books/views.py

WHY ModelViewSet: Instead of writing 5 separate views (list, create, retrieve,
update, destroy), ModelViewSet gives us ALL of them in one class.
DRF routes the HTTP method to the right action automatically.
"""

from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend

from .models import Book
from .serializers import BookListSerializer, BookDetailSerializer
from .permissions import IsAdminOrReadOnly


class BookViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Book CRUD operations.

    Provides:
        GET    /books/          → list()
        POST   /books/          → create()
        GET    /books/<id>/     → retrieve()
        PUT    /books/<id>/     → update()
        PATCH  /books/<id>/     → partial_update()
        DELETE /books/<id>/     → destroy()

    WHY select_related is NOT needed here (no FK on Book).
    But .all() is used so Django can build a QuerySet we can further filter.
    """

    queryset = Book.objects.all()
    permission_classes = [IsAdminOrReadOnly]

    # -----------------------------------------------------------------------
    # SEARCH & FILTER CONFIGURATION
    # WHY: These backends enable query params:
    #   ?search=django        → searches title and author
    #   ?ordering=title       → sort by title
    #   ?ordering=-created_at → sort newest first (- = descending)
    # -----------------------------------------------------------------------
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['author']          # ?author=tolkien
    search_fields = ['title', 'author', 'isbn']   # ?search=tolkien
    ordering_fields = ['title', 'author', 'created_at']
    ordering = ['title']                   # Default sort

    def get_serializer_class(self):
        """
        WHY: Different actions need different serializers.
        - list: use lightweight serializer (fewer fields, faster)
        - everything else: use detailed serializer (full data for create/update/view)
        """
        if self.action == 'list':
            return BookListSerializer
        return BookDetailSerializer

    def perform_destroy(self, instance):
        """
        WHY: Before deleting a book, check if any copies are currently borrowed.
        Deleting a book with active borrows would leave orphaned BorrowRecord rows.
        We import here to avoid circular imports.
        """
        from borrowings.models import BorrowRecord
        active_borrows = BorrowRecord.objects.filter(
            book=instance,
            returned_at__isnull=True
        ).count()

        if active_borrows > 0:
            from rest_framework.exceptions import ValidationError
            raise ValidationError(
                f"Cannot delete this book. It has {active_borrows} active borrow(s). "
                "Wait for all copies to be returned first."
            )

        instance.delete()
