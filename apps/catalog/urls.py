from django.urls import path

from . import views

app_name = "public"
urlpatterns = [
    path("", views.home, name="home"),
    path("bang-gia/", views.price_list, name="price_list"),
]
