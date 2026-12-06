from django.urls import path

from . import views

app_name = "repairs"
urlpatterns = [
    path("", views.order_list, name="list"),
    path("tiep-nhan/", views.order_create, name="create"),
    path("viec-cua-toi/", views.my_tasks, name="my_tasks"),
    path("<int:pk>/", views.order_detail, name="detail"),
    path("<int:pk>/thong-tin/", views.update_info, name="update_info"),
    path("<int:pk>/dich-vu/", views.add_service, name="add_service"),
    path("<int:pk>/dich-vu/<int:item_id>/xoa/", views.remove_service, name="remove_service"),
    path("<int:pk>/phu-tung/", views.add_part, name="add_part"),
    path("<int:pk>/phu-tung/<int:item_id>/xoa/", views.remove_part, name="remove_part"),
    path("<int:pk>/trang-thai/<str:status>/", views.change_status, name="change_status"),
    path("<int:pk>/tien-do/", views.add_progress, name="add_progress"),
    path("<int:pk>/anh/", views.add_photo, name="add_photo"),
    path("<int:pk>/in-bao-gia/", views.print_quote, name="print_quote"),
    path("cua-toi/<int:pk>/", views.customer_detail, name="customer_detail"),
    path("cua-toi/<int:pk>/phan-hoi/", views.customer_decide, name="customer_decide"),
]
