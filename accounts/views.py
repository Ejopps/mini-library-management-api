"""
ACCOUNTS VIEWS
File: accounts/views.py

WHY: Views contain the business logic that handles HTTP requests
and returns HTTP responses. In DRF, we use class-based views (CBVs)
for cleaner, reusable code.
"""

from django.contrib.auth.models import User
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import RegisterSerializer, UserProfileSerializer


class RegisterView(generics.CreateAPIView):
    """
    POST /api/register/
    Registers a new user account.

    WHY AllowAny: Registration must be public — users don't have
    tokens yet when they're signing up! We override the global
    IsAuthenticated permission just for this view.
    """
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # WHY: After registration, we immediately issue JWT tokens so the
        # user doesn't have to make a separate login request.
        refresh = RefreshToken.for_user(user)

        return Response({
            "message": "Registration successful.",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
            },
            "tokens": {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    """
    POST /api/login/
    Accepts {username, password} and returns JWT access + refresh tokens.

    WHY: We extend SimpleJWT's built-in TokenObtainPairView instead of
    building from scratch. It handles credential validation, token generation,
    and error responses for us. DRY principle.

    WHY AllowAny: Same reason as register — user has no token yet.
    """
    permission_classes = [AllowAny]


class LogoutView(APIView):
    """
    POST /api/logout/
    Blacklists the refresh token, effectively logging out the user.

    WHY: JWTs are stateless — the server doesn't store them. To "logout",
    we blacklist the refresh token so it can't be used to generate new
    access tokens. The existing access token will expire on its own (60 min).
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if not refresh_token:
                return Response(
                    {"error": "Refresh token is required."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"message": "Successfully logged out."},
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {"error": "Invalid or expired token."},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserProfileView(generics.RetrieveAPIView):
    """
    GET /api/profile/
    Returns the currently logged-in user's profile.

    WHY: request.user is automatically populated by DRF's JWT authentication
    middleware. We just return it.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        # WHY: Return the currently authenticated user, not a URL param lookup.
        return self.request.user
