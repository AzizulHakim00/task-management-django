from django.contrib.auth import views as auth_views
from django.urls import path

from . import views


app_name = "users"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path(
        "password/",
        auth_views.PasswordChangeView.as_view(
            template_name="users/password_change.html",
            success_url="/account/profile/",
        ),
        name="password_change",
    ),
]
