from django.shortcuts import render

from .models import ServiceCategory


def home(request):
    return render(request, "public/home.html")


def price_list(request):
    categories = ServiceCategory.objects.prefetch_related("services")
    return render(request, "public/price_list.html", {"categories": categories})
