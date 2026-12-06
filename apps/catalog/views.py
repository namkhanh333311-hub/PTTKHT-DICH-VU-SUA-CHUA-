from django.contrib import messages
from django.db.models import Avg, Count, Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.decorators import role_required
from apps.warranty.models import Review

from .forms import CategoryForm, ServiceForm
from .models import Service, ServiceCategory


def home(request):
    services = Service.objects.filter(is_active=True).select_related("category")[:6]
    reviews = Review.objects.select_related("order__vehicle__customer").order_by("-created_at")[:3]
    stats = Review.objects.aggregate(avg=Avg("rating"), n=Count("id"))
    return render(request, "public/home.html", {"services": services, "reviews": reviews, "stats": stats})


def price_list(request):
    vtype = request.GET.get("loai", "")
    services = Service.objects.filter(is_active=True)
    if vtype in (Service.VehicleType.CAR, Service.VehicleType.MOTORBIKE):
        services = services.filter(vehicle_type__in=[vtype, Service.VehicleType.ALL])
    categories = ServiceCategory.objects.prefetch_related(Prefetch("services", queryset=services))
    return render(request, "public/price_list.html", {"categories": categories, "vtype": vtype})


@role_required("manager")
def service_list(request):
    services = Service.objects.select_related("category")
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã thêm nhóm dịch vụ.")
        return redirect("catalog:service_list")
    return render(request, "manager/service_list.html", {"services": services, "form": form})


@role_required("manager")
def service_create(request):
    form = ServiceForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã thêm dịch vụ.")
        return redirect("catalog:service_list")
    return render(request, "manager/form.html", {"title": "Thêm dịch vụ", "forms": [form], "back": "catalog:service_list"})


@role_required("manager")
def service_edit(request, pk):
    service = get_object_or_404(Service, pk=pk)
    form = ServiceForm(request.POST or None, instance=service)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã cập nhật dịch vụ.")
        return redirect("catalog:service_list")
    return render(request, "manager/form.html", {"title": f"Sửa dịch vụ: {service.name}", "forms": [form], "back": "catalog:service_list"})
