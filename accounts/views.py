from django.shortcuts import render

# Create your views here.
from rest_framework import generics, viewsets, mixins, status, permissions
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

from rest_framework.views import APIView
from drf_spectacular.types import OpenApiTypes

from .models import User, UserProfile
from .serializers import (
    CustomTokenObtainPairSerializer,
    RegistrationSerializer,
    UserProfileSerializer,
    UserSerializer,
    UserSerializer,
)
from dj_rest_auth.registration.views import RegisterView


from rest_framework_simplejwt.tokens import RefreshToken
from dj_rest_auth.views import LoginView

from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView


@extend_schema(tags=["Authentication"])
class CustomRegisterView(RegisterView):
    serializer_class = RegistrationSerializer

    @extend_schema(
        summary="User Registration",
        description="Register a new user account",
        request=RegistrationSerializer,
        examples=[
            OpenApiExample(
                "Example Request",
                value={
                    "username": "string",
                    "email": "user@example.com",
                    "password1": "string",
                    "password2": "string",
                    "first_name": "string",
                    "last_name": "string",
                    "phone": "string",
                },
                request_only=True,
            ),
            OpenApiExample(
                "Example Response",
                value={
                    "access": "string",
                    "refresh": "string",
                    "user": {
                        "id": 0,
                        "email": "user@example.com",
                        "username": "string",
                        "first_name": "string",
                        "last_name": "string",
                        "phone": "string",
                        "profile": {"date_of_birth": None, "profile_picture": None},
                    },
                },
                response_only=True,
            ),
        ],
    )
    def post(self, request, *args, **kwargs):
        serializer = RegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            try:
                # Generate JWT tokens
                refresh = RefreshToken.for_user(user)
                access_token = str(refresh.access_token)

                return Response(
                    {
                        "refresh": str(refresh),
                        "access": access_token,
                        "user": {
                            "id": str(user.id),
                            "email": user.email,
                            "username": user.username,
                            "first_name": user.first_name,
                            "last_name": user.last_name,
                        },
                    },
                    status=status.HTTP_201_CREATED,
                )

            except Exception as e:
                return Response(
                    {"error": "Token generation failed"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.profile


class UserDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer