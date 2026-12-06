from django.urls import path

from . import views

app_name = "inventory"
urlpatterns = [
    path("", views.stock, name="stock"),
    path("phu-tung/them/", views.part_create, name="part_create"),
    path("phu-tung/<int:pk>/sua/", views.part_edit, name="part_edit"),
    path("nha-cung-cap/", views.supplier_list, name="suppliers"),
    path("nhap-kho/", views.receipt_list, name="receipts"),
    path("nhap-kho/tao/", views.receipt_create, name="receipt_create"),
    path("nhap-kho/<int:pk>/", views.receipt_detail, name="receipt_detail"),
]
