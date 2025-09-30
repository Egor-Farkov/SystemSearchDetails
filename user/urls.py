from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, reverse_lazy

from user.apps import UserConfig
from user.forms import UserLoginForms
from user.views import (CustomUserCreationView, UserUpdateView,
                        valid_user_from_email)

app_name = UserConfig.name

urlpatterns = [
    path("register/", CustomUserCreationView.as_view(), name="register"),
    path(
        "",
        LoginView.as_view(
            template_name="login.html",
            form_class=UserLoginForms,
            next_page=reverse_lazy("main:main"),
        ),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("valid_token/<str:token>", valid_user_from_email, name="valid_token"),
    path("profile/<int:pk>", UserUpdateView.as_view(), name="profile"),
]
