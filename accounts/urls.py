"""
ACCOUNTS URL PATTERNS
File: accounts/urls.py

WHY: Each app owns its URL patterns — keeps things modular.
The root urls.py includes these with the 'api/' prefix.
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import RegisterView, LoginView, LogoutView, UserProfileView

urlpatterns = [
    # POST — Register a new user
    path('register/', RegisterView.as_view(), name='register'),

    # POST — Login: returns access + refresh tokens
    path('login/', LoginView.as_view(), name='login'),

    # POST — Refresh: exchange refresh token for a new access token
    # WHY: Access tokens expire in 60 min. Client uses this to silently refresh.
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # POST — Logout: blacklist refresh token
    path('logout/', LogoutView.as_view(), name='logout'),

    # GET — View own profile
    path('profile/', UserProfileView.as_view(), name='profile'),
]
