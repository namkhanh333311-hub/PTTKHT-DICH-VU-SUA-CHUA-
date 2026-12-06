from django.urls import path

from . import views

app_name = "billing"
urlpatterns = [
    path("", views.invoice_list, name="list"),
    path("lap/<int:order_pk>/", views.invoice_create, name="create"),
    path("<int:pk>/", views.invoice_detail, name="detail"),
    path("<int:pk>/thu-tien/", views.add_payment, name="add_payment"),
    path("<int:pk>/in/", views.invoice_print, name="print"),
]
