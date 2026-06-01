"""URL routing for the accounts app (auth endpoints)."""
from __future__ import annotations

from django.urls import path

from apps.accounts.views import LoginView, LogoutView, MeView, SignupView, refresh_view

urlpatterns = [
    path("signup", SignupView.as_view(), name="signup"),
    path("login", LoginView.as_view(), name="login"),
    path("logout", LogoutView.as_view(), name="logout"),
    path("refresh", refresh_view, name="token-refresh"),
    path("me", MeView.as_view(), name="me"),
]
