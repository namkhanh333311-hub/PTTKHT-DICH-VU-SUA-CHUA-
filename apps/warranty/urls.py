from django.urls import path

from . import views

app_name = "warranty"
urlpatterns = [
    path("", views.my_warranties, name="mine"),
]
