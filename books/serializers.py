"""
BOOKS SERIALIZERS
File: books/serializers.py

WHY: We use two serializers for books:
1. BookListSerializer — lightweight, for list views (less data, faster)
2. BookDetailSerializer — full data, for single book views and writes
This is a common DRF pattern called "serializer per action".
"""

from rest_framework import serializers
from .models import Book


class BookListSerializer(serializers.ModelSerializer):
    """
    Used for GET /books/ — returns a summary of each book.
    WHY: In a list with 100 books, we don't need every field.
    Fewer fields = smaller payload = faster API.
    """
    is_available = serializers.ReadOnlyField()  # Exposes our @property

    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'isbn', 'available_copies', 'is_available')


class BookDetailSerializer(serializers.ModelSerializer):
    """
    Used for GET/POST/PUT/PATCH /books/<id>/ — full book data.

    WHY: available_copies is read_only here.
    Admins should NOT directly set available_copies when creating/updating a book.
    It's computed from total_copies minus active borrows.
    When an admin updates total_copies, we recalculate available_copies
    in the validate() method.
    """
    is_available = serializers.ReadOnlyField()

    class Meta:
        model = Book
        fields = ('id', 'title', 'author', 'isbn', 'description',
                  'total_copies', 'available_copies', 'is_available',
                  'created_at', 'updated_at')
        read_only_fields = ('id', 'available_copies', 'created_at', 'updated_at')

    def validate_isbn(self, value):
        """
        WHY: ISBNs must be numeric and either 10 or 13 digits.
        Catching this early gives the admin a clear error message.
        """
        clean_isbn = value.replace('-', '').replace(' ', '')
        if not clean_isbn.isdigit():
            raise serializers.ValidationError("ISBN must contain only digits.")
        if len(clean_isbn) not in [10, 13]:
            raise serializers.ValidationError("ISBN must be 10 or 13 digits.")
        return clean_isbn

    def validate(self, attrs):
        """
        WHY: When creating a book, available_copies should start equal to
        total_copies (all copies are on the shelf, none borrowed yet).
        """
        # Only on creation (no instance yet)
        if self.instance is None:
            attrs['available_copies'] = attrs.get('total_copies', 1)
        return attrs

    def update(self, instance, validated_data):
        """
        WHY: When an admin changes total_copies on an existing book,
        we need to update available_copies proportionally.
        Example: Library had 5 total, 3 available (2 borrowed).
        Admin increases to 8 total → available should become 6 (still 2 borrowed).
        """
        if 'total_copies' in validated_data:
            borrowed = instance.total_copies - instance.available_copies
            new_total = validated_data['total_copies']
            new_available = max(0, new_total - borrowed)
            validated_data['available_copies'] = new_available

        return super().update(instance, validated_data)
