from django.urls import path

from . import views

app_name = "warranty"
urlpatterns = [
    path("", views.my_warranties, name="mine"),
    path("<int:pk>/yeu-cau/", views.claim_create, name="claim_create"),
    path("danh-gia/<int:order_pk>/", views.review_create, name="review_create"),
    path("yeu-cau/", views.claim_list, name="claims"),
    path("yeu-cau/<int:pk>/", views.claim_respond, name="claim_respond"),
    path("danh-gia/", views.review_list, name="reviews"),
]
