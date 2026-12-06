from django.urls import path

from . import views

app_name = "public"
urlpatterns = [
    path("", views.home, name="home"),
    path("bang-gia/", views.price_list, name="price_list"),
]

# Quản lý dịch vụ (namespace riêng, include trong config/urls.py)
manage_patterns = ([
    path("", views.service_list, name="service_list"),
    path("them/", views.service_create, name="service_create"),
    path("<int:pk>/sua/", views.service_edit, name="service_edit"),
], "catalog")
