from django.urls import path

from . import views

app_name = "appointments"
urlpatterns = [
    path("dat-lich/", views.book, name="book"),
    path("cua-toi/", views.my_appointments, name="mine"),
    path("cua-toi/<int:pk>/huy/", views.cancel_mine, name="cancel_mine"),
    path("", views.appointment_list, name="list"),
    path("<int:pk>/<str:status>/", views.set_status, name="set_status"),
]
