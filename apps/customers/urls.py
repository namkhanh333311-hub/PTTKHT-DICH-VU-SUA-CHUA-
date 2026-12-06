from django.urls import path

from . import views

app_name = "customers"
urlpatterns = [
    # khách hàng
    path("xe-cua-toi/", views.my_vehicles, name="my_vehicles"),
    path("lich-su/", views.history, name="history"),
    path("hoa-don/", views.invoices, name="invoices"),
    # nhân viên
    path("", views.customer_list, name="list"),
    path("them/", views.customer_create, name="create"),
    path("<int:pk>/", views.customer_detail, name="detail"),
    path("xe/<int:pk>/sua/", views.vehicle_edit, name="vehicle_edit"),
]
