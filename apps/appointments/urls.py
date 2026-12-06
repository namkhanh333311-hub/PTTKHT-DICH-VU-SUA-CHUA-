from django.urls import path

from . import views

app_name = "appointments"
urlpatterns = [
    path("dat-lich/", views.book, name="book"),
    path("", views.appointment_list, name="list"),
]
