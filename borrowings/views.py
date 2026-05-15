"""
BORROWINGS VIEWS
File: borrowings/views.py

WHY: This module contains the most critical business logic —
borrowing and returning books. We need atomic database operations
here to prevent race conditions.
"""

from django.db import transaction
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from books.models import Book
from .models import BorrowRecord
from .serializers import BorrowRecordSerializer


class BorrowBookView(APIView):
    """
    POST /api/borrow/<book_id>/
    Allows an authenticated user to borrow a book.

    VALIDATION RULES (in order):
    1. Book must exist
    2. Book must have available copies (available_copies > 0)
    3. User must not already have an active borrow for this same book
    """
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, book_id):
        """
        WHY @transaction.atomic:
        We perform two operations:
        1. Create a BorrowRecord
        2. Decrease book.available_copies

        If operation 2 fails, operation 1 must be rolled back too.
        transaction.atomic() wraps both in a single database transaction —
        either BOTH succeed, or NEITHER does. This prevents data corruption.
        """

        # STEP 1: Get the book or return 404
        try:
            # WHY select_for_update(): Locks the book row in the DB during
            # this transaction. Prevents two users from borrowing the last
            # copy simultaneously (race condition protection).
            book = Book.objects.select_for_update().get(id=book_id)
        except Book.DoesNotExist:
            return Response(
                {"error": f"Book with id {book_id} not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # STEP 2: Check availability
        if book.available_copies <= 0:
            return Response(
                {
                    "error": "No copies available.",
                    "book": book.title,
                    "available_copies": 0
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # STEP 3: Check if user already has this book borrowed
        # WHY returned_at__isnull=True: We only care about ACTIVE borrows.
        # A user CAN borrow a book they previously borrowed and returned.
        already_borrowed = BorrowRecord.objects.filter(
            user=request.user,
            book=book,
            returned_at__isnull=True  # Active borrow (not yet returned)
        ).exists()

        if already_borrowed:
            return Response(
                {
                    "error": "You already have this book borrowed.",
                    "book": book.title,
                    "hint": "Return the book first before borrowing it again."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # STEP 4: Create the borrow record
        borrow_record = BorrowRecord.objects.create(
            user=request.user,
            book=book,
            # WHY: Set a 14-day due date automatically (production feature)
            due_date=timezone.now() + timezone.timedelta(days=14)
        )

        # STEP 5: Decrease available copies
        book.borrow_copy()  # This method handles the decrement + save

        return Response(
            {
                "message": f"Successfully borrowed '{book.title}'.",
                "borrow_record_id": borrow_record.id,
                "book_title": book.title,
                "borrowed_at": borrow_record.borrowed_at,
                "due_date": borrow_record.due_date,
                "book_available_copies_remaining": book.available_copies
            },
            status=status.HTTP_201_CREATED
        )


class ReturnBookView(APIView):
    """
    POST /api/return/<book_id>/
    Allows an authenticated user to return a borrowed book.

    WHY POST instead of PUT/PATCH:
    "Return" is an ACTION (verb), not a resource update.
    Using POST for actions is a common and acceptable REST pattern.
    """
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, book_id):

        # STEP 1: Get the book
        try:
            book = Book.objects.select_for_update().get(id=book_id)
        except Book.DoesNotExist:
            return Response(
                {"error": f"Book with id {book_id} not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # STEP 2: Find the active borrow record for this user + book
        try:
            borrow_record = BorrowRecord.objects.get(
                user=request.user,
                book=book,
                returned_at__isnull=True  # Must be an active (unreturned) borrow
            )
        except BorrowRecord.DoesNotExist:
            return Response(
                {
                    "error": "No active borrow found for this book.",
                    "book": book.title,
                    "hint": "You either haven't borrowed this book, or already returned it."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # STEP 3: Mark the record as returned
        # WHY timezone.now(): Always use timezone-aware datetimes to
        # avoid bugs with daylight saving time and UTC offsets.
        borrow_record.returned_at = timezone.now()
        borrow_record.save(update_fields=['returned_at'])

        # STEP 4: Increase available copies
        book.return_copy()  # Handles the increment + save

        return Response(
            {
                "message": f"Successfully returned '{book.title}'.",
                "borrow_record_id": borrow_record.id,
                "book_title": book.title,
                "borrowed_at": borrow_record.borrowed_at,
                "returned_at": borrow_record.returned_at,
                "duration_days": borrow_record.duration_days,
            },
            status=status.HTTP_200_OK
        )


class MyBorrowsView(generics.ListAPIView):
    """
    GET /api/my-borrows/
    Returns the authenticated user's complete borrow history.

    Supports:
      ?active=true   → only currently borrowed books
      ?active=false  → only returned books (history)
    """
    permission_classes = [IsAuthenticated]
    serializer_class = BorrowRecordSerializer

    def get_queryset(self):
        """
        WHY: We override get_queryset() to filter records to the
        CURRENT USER ONLY. This is critical — users must not see
        each other's borrow history.

        select_related('book', 'user'): WHY? Without this, Django makes
        a separate SQL query for each borrow record to fetch book & user data.
        With 100 borrows, that's 100 extra queries (N+1 problem).
        select_related() fetches everything in ONE JOIN query.
        """
        queryset = BorrowRecord.objects.filter(
            user=self.request.user
        ).select_related('book', 'user')

        # Optional filter: ?active=true or ?active=false
        active_param = self.request.query_params.get('active')
        if active_param is not None:
            if active_param.lower() == 'true':
                queryset = queryset.filter(returned_at__isnull=True)
            elif active_param.lower() == 'false':
                queryset = queryset.filter(returned_at__isnull=False)

        return queryset
