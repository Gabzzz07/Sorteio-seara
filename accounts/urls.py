from django.urls import path

from accounts.views import (
    LoginAPIView,
    UserAPIView,
    CurrentUserAPIView,
    ValidateCepAPIView,
)

from rest_framework_simplejwt.views import TokenRefreshView


urlpatterns = [
    path(
        "login/",
        LoginAPIView.as_view(),
        name="login"
    ),

    path(
        "refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh"
    ),

    path(
        "users/",
        UserAPIView.as_view(),
        name="user_list_create"
    ),

    path(
        "users/me/",
        CurrentUserAPIView.as_view(),
        name="current_user"
    ),

    path(
        "users/validate-cep/",
        ValidateCepAPIView.as_view(),
        name="validate_cep"
    ),
]