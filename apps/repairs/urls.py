from django.urls import path

from . import views

app_name = "repairs"
urlpatterns = [
    path("", views.order_list, name="list"),
    path("viec-cua-toi/", views.my_tasks, name="my_tasks"),
    path("<int:pk>/", views.order_detail, name="detail"),
]
