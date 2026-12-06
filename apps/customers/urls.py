from django.urls import path

from . import views

app_name = "customers"
urlpatterns = [
    path("xe-cua-toi/", views.my_vehicles, name="my_vehicles"),
    path("lich-su/", views.history, name="history"),
    path("hoa-don/", views.invoices, name="invoices"),
]
