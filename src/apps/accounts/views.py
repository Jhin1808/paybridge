"""Auth views: signup, login (JWT), refresh, logout.

Week 2 assignments live here.
"""
from __future__ import annotations

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.models import Membership, Organization, User
from apps.accounts.serializers import SignupSerializer, UserSerializer


class SignupView(generics.CreateAPIView):
    """POST /api/v1/auth/signup

    Creates a user, an Organization, and an owner Membership, all in
    one transaction. Returns user + JWT tokens.
    """

    queryset = User.objects.all()
    serializer_class = SignupSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        # TODO(week-2, assignment 2.1-2.2): implement the signup flow.
        #
        #   1. Validate serializer
        #   2. transaction.atomic:
        #        user = User.objects.create_user(email, password, full_name=...)
        #        org = Organization.objects.create(name=email's domain or default)
        #        Membership.objects.create(user=user, organization=org, role="owner")
        #   3. Issue JWT tokens for `user`
        #   4. Return {"user": UserSerializer(user).data, "access": ..., "refresh": ...}
        raise NotImplementedError("SignupView — see assignment 2.1-2.2")


class LoginView(generics.GenericAPIView):
    """POST /api/v1/auth/login { email, password } -> JWT tokens."""

    permission_classes = [AllowAny]
    serializer_class = UserSerializer

    def post(self, request, *args, **kwargs):
        # TODO(week-2, assignment 2.3): implement login.
        #
        #   1. Get email + password from request.data
        #   2. user = authenticate(email=email, password=password)
        #   3. If None: raise AuthenticationFailed
        #   4. tokens = RefreshToken.for_user(user)
        #   5. Return {"access": str(tokens.access_token), "refresh": str(tokens)}
        raise NotImplementedError("LoginView — see assignment 2.3")


class LogoutView(generics.GenericAPIView):
    """POST /api/v1/auth/logout { refresh } -> blacklist the refresh token."""

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        # TODO(week-2, assignment 2.3): blacklist the refresh token.
        #
        #   refresh = request.data["refresh"]
        #   token = RefreshToken(refresh)
        #   token.blacklist()
        #   return Response(status=204)
        raise NotImplementedError("LogoutView — see assignment 2.3")


class MeView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/v1/auth/me -> the current user."""

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self) -> User:
        return self.request.user


# TokenRefreshView is provided by SimpleJWT — just re-export.
refresh_view = TokenRefreshView.as_view()
