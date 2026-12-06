from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone

from apps.accounts.decorators import role_required
from apps.appointments.models import Appointment
from apps.billing.models import Payment
from apps.inventory.models import Part
from apps.repairs.models import RepairOrder


@role_required("manager")
def dashboard(request):
    today = timezone.localdate()
    month_payments = Payment.objects.filter(paid_at__year=today.year, paid_at__month=today.month)
    context = {
        "appointments_today": Appointment.objects.filter(scheduled_at__date=today).count(),
        "orders_in_progress": RepairOrder.objects.filter(status=RepairOrder.Status.IN_PROGRESS).count(),
        "revenue_month": sum(p.amount for p in month_payments),
        "low_stock": [p for p in Part.objects.all() if p.is_low_stock],
        "orders_by_status": RepairOrder.objects.values("status").annotate(n=Count("id")),
    }
    return render(request, "manager/dashboard.html", context)
