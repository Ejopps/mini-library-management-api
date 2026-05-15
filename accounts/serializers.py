"""
ACCOUNTS SERIALIZERS
File: accounts/serializers.py

WHY: Serializers convert complex Python objects (like Django models) to JSON
and vice versa. They also handle validation — think of them as Django Forms
for APIs.
"""

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.validators import UniqueValidator


class RegisterSerializer(serializers.ModelSerializer):
    """
    Handles new user registration.

    WHY these fields are defined explicitly:
    - email: We add a UniqueValidator so two users can't share an email.
    - password/password2: We add write_only=True so passwords are NEVER
      returned in API responses (security best practice).
    """

    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all(),
                                   message="A user with this email already exists.")]
    )

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],  # Runs Django's built-in password strength checks
        style={'input_type': 'password'}
    )

    password2 = serializers.CharField(
        write_only=True,
        required=True,
        label="Confirm Password",
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        # WHY: Only expose these fields. Never expose password hashes.
        fields = ('id', 'username', 'email', 'first_name', 'last_name',
                  'password', 'password2')
        extra_kwargs = {
            'first_name': {'required': False},
            'last_name': {'required': False},
        }

    def validate(self, attrs):
        """
        WHY: Cross-field validation. We confirm both passwords match
        BEFORE attempting to create the user.
        """
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."}
            )
        return attrs

    def create(self, validated_data):
        """
        WHY: We remove password2 (not a model field) and use
        create_user() instead of create() because create_user()
        automatically hashes the password. Never store plain-text passwords.
        """
        validated_data.pop('password2')

        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
        )
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Read-only serializer to display user info.
    WHY: Separate from RegisterSerializer — concerns are different.
    This one is purely for output, not input.
    """

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name',
                  'is_staff', 'date_joined')
        read_only_fields = fields  # Prevent modification through this serializer
