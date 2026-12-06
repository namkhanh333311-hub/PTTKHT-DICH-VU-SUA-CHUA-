from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.decorators import role_required
from apps.billing.models import Invoice
from apps.repairs.models import RepairOrder

from .forms import CustomerForm, VehicleForm
from .models import Customer, Vehicle
from .utils import get_customer

# ---------- Khu vực khách hàng ----------


@login_required
def my_vehicles(request):
    customer = get_customer(request.user)
    form = VehicleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        vehicle = form.save(commit=False)
        vehicle.customer = customer
        vehicle.save()
        messages.success(request, f"Đã thêm xe {vehicle.license_plate}.")
        return redirect("customers:my_vehicles")
    vehicles = customer.vehicles.annotate(n_orders=Count("repair_orders"))
    active_orders = RepairOrder.objects.filter(vehicle__customer=customer).exclude(
        status__in=[RepairOrder.Status.DELIVERED, RepairOrder.Status.CANCELLED]
    ).select_related("vehicle")
    return render(request, "customer/my_vehicles.html", {
        "vehicles": vehicles, "form": form, "active_orders": active_orders,
    })


@login_required
def history(request):
    customer = get_customer(request.user)
    orders = RepairOrder.objects.filter(vehicle__customer=customer).select_related("vehicle")
    return render(request, "customer/history.html", {"orders": orders})


@login_required
def invoices(request):
    customer = get_customer(request.user)
    items = Invoice.objects.filter(order__vehicle__customer=customer).select_related("order__vehicle")
    return render(request, "customer/invoices.html", {"invoices": items})


# ---------- Nhân viên quản lý khách hàng ----------


@role_required("advisor")
def customer_list(request):
    q = request.GET.get("q", "").strip()
    customers = Customer.objects.annotate(n_vehicles=Count("vehicles", distinct=True))
    if q:
        customers = customers.filter(
            Q(full_name__icontains=q) | Q(phone__icontains=q) | Q(vehicles__license_plate__icontains=q)
        ).distinct()
    return render(request, "advisor/customer_list.html", {"customers": customers, "q": q})


@role_required("advisor")
def customer_create(request):
    form = CustomerForm(request.POST or None, prefix="c")
    vform = VehicleForm(request.POST or None, prefix="v")
    if request.method == "POST" and form.is_valid() and vform.is_valid():
        customer = form.save()
        vehicle = vform.save(commit=False)
        vehicle.customer = customer
        vehicle.save()
        messages.success(request, f"Đã thêm khách hàng {customer.full_name}.")
        return redirect("customers:detail", customer.pk)
    return render(request, "advisor/form.html", {
        "title": "Thêm khách hàng & xe", "forms": [form, vform], "back": "customers:list",
    })


@role_required("advisor")
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer, prefix="c")
    vform = VehicleForm(prefix="v")
    if request.method == "POST":
        if "save_customer" in request.POST and form.is_valid():
            form.save()
            messages.success(request, "Đã cập nhật thông tin khách hàng.")
            return redirect("customers:detail", pk)
        if "add_vehicle" in request.POST:
            vform = VehicleForm(request.POST, prefix="v")
            if vform.is_valid():
                vehicle = vform.save(commit=False)
                vehicle.customer = customer
                vehicle.save()
                messages.success(request, f"Đã thêm xe {vehicle.license_plate}.")
                return redirect("customers:detail", pk)
    orders = RepairOrder.objects.filter(vehicle__customer=customer).select_related("vehicle")
    return render(request, "advisor/customer_detail.html", {
        "customer": customer, "form": form, "vform": vform, "orders": orders,
    })


@role_required("advisor")
def vehicle_edit(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    form = VehicleForm(request.POST or None, instance=vehicle)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã cập nhật xe.")
        return redirect("customers:detail", vehicle.customer_id)
    return render(request, "advisor/form.html", {
        "title": f"Sửa xe {vehicle.license_plate}", "forms": [form], "back": "customers:list",
    })
