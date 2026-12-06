from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "accounts"
urlpatterns = [
    path("dang-nhap/", auth_views.LoginView.as_view(template_name="accounts/login.html"), name="login"),
    path("dang-xuat/", auth_views.LogoutView.as_view(), name="logout"),
    path("dang-ky/", views.register, name="register"),
    path("ho-so/", views.profile, name="profile"),
    path("nhan-vien/", views.staff_list, name="staff_list"),
    path("nhan-vien/them/", views.staff_create, name="staff_create"),
    path("nhan-vien/<int:pk>/sua/", views.staff_edit, name="staff_edit"),
    path("", views.dashboard, name="dashboard"),
]
