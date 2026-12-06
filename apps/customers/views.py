from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.billing.models import Invoice
from apps.repairs.models import RepairOrder

from .models import Vehicle


@login_required
def my_vehicles(request):
    vehicles = Vehicle.objects.filter(customer__user=request.user)
    return render(request, "customer/my_vehicles.html", {"vehicles": vehicles})


@login_required
def history(request):
    orders = RepairOrder.objects.filter(vehicle__customer__user=request.user).select_related("vehicle")
    return render(request, "customer/history.html", {"orders": orders})


@login_required
def invoices(request):
    items = Invoice.objects.filter(order__vehicle__customer__user=request.user).select_related("order")
    return render(request, "customer/invoices.html", {"invoices": items})
