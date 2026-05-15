"""
BORROWINGS SERIALIZERS
File: borrowings/serializers.py
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import BorrowRecord
from books.serializers import BookListSerializer


class BorrowRecordSerializer(serializers.ModelSerializer):
    """
    Full borrow record — includes nested book and user info.

    WHY nested serializers: Instead of returning book_id=5, we return
    the full book object. This saves the frontend from making a second
    API call to look up book details. Called "eager loading" via serializer nesting.
    """

    # WHY: Nest the book serializer for rich output
    book = BookListSerializer(read_only=True)

    # WHY: Expose readable username instead of just user_id
    username = serializers.CharField(source='user.username', read_only=True)

    # Expose our computed @properties
    is_active = serializers.ReadOnlyField()
    duration_days = serializers.ReadOnlyField()

    class Meta:
        model = BorrowRecord
        fields = (
            'id', 'username', 'book',
            'borrowed_at', 'returned_at', 'due_date',
            'is_active', 'duration_days'
        )
        read_only_fields = fields  # WHY: This serializer is output-only


class BorrowActionSerializer(serializers.Serializer):
    """
    WHY a separate Serializer (not ModelSerializer): The borrow and return
    actions don't map cleanly to a single model's fields. The book is
    in the URL, not the request body. This serializer handles the
    response format for borrow/return actions.
    """
    message = serializers.CharField()
    borrow_record_id = serializers.IntegerField()
    book_title = serializers.CharField()
    borrowed_at = serializers.DateTimeField()
    returned_at = serializers.DateTimeField(allow_null=True)
