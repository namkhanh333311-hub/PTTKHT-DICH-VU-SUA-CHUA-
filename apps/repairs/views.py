from django.shortcuts import get_object_or_404, render

from apps.accounts.decorators import role_required

from .models import RepairOrder


@role_required("advisor")
def order_list(request):
    orders = RepairOrder.objects.select_related("vehicle", "technician")
    return render(request, "advisor/repair_orders.html", {"orders": orders})


@role_required("technician")
def my_tasks(request):
    orders = RepairOrder.objects.filter(technician=request.user).exclude(
        status__in=[RepairOrder.Status.DELIVERED, RepairOrder.Status.CANCELLED]
    )
    return render(request, "technician/my_tasks.html", {"orders": orders})


@role_required("advisor", "technician")
def order_detail(request, pk):
    order = get_object_or_404(RepairOrder, pk=pk)
    return render(request, "technician/order_detail.html", {"order": order})
