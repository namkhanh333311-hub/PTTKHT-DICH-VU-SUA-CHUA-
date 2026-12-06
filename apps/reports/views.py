from django.db.models import Avg, Count, F, Q, Sum
from django.db.models.functions import ExtractMonth
from django.shortcuts import render
from django.utils import timezone

from apps.accounts.decorators import role_required
from apps.accounts.models import User
from apps.appointments.models import Appointment
from apps.billing.models import Invoice, Payment
from apps.inventory.models import Part
from apps.repairs.models import RepairOrder, RepairPartItem, RepairServiceItem
from apps.warranty.models import Review, WarrantyClaim


@role_required("manager")
def dashboard(request):
    today = timezone.localdate()
    month_payments = Payment.objects.filter(paid_at__year=today.year, paid_at__month=today.month)
    status_counts = dict(RepairOrder.objects.values_list("status").annotate(n=Count("id")))
    context = {
        "today": today,
        "appointments_today": Appointment.objects.filter(scheduled_at__date=today).exclude(
            status=Appointment.Status.CANCELLED).count(),
        "pending_appointments": Appointment.objects.filter(status=Appointment.Status.PENDING).count(),
        "orders_in_progress": status_counts.get(RepairOrder.Status.IN_PROGRESS, 0),
        "revenue_today": Payment.objects.filter(paid_at__date=today).aggregate(s=Sum("amount"))["s"] or 0,
        "revenue_month": month_payments.aggregate(s=Sum("amount"))["s"] or 0,
        "unpaid": Invoice.objects.exclude(status=Invoice.Status.PAID).count(),
        "low_stock": Part.objects.filter(quantity__lte=F("min_quantity")),
        "orders_by_status": [(label, status_counts.get(value, 0)) for value, label in RepairOrder.Status.choices],
        "recent_orders": RepairOrder.objects.select_related("vehicle", "technician")[:8],
        "pending_claims": WarrantyClaim.objects.filter(status=WarrantyClaim.Status.PENDING).count(),
        "rating": Review.objects.aggregate(a=Avg("rating"), n=Count("id")),
    }
    return render(request, "manager/dashboard.html", context)


@role_required("manager")
def statistics(request):
    today = timezone.localdate()
    try:
        year = int(request.GET.get("nam", today.year))
    except ValueError:
        year = today.year

    # Doanh thu theo tháng (theo tiền thực thu)
    by_month = dict(
        Payment.objects.filter(paid_at__year=year).annotate(m=ExtractMonth("paid_at"))
        .values_list("m").annotate(s=Sum("amount"))
    )
    months = [(m, by_month.get(m, 0)) for m in range(1, 13)]
    max_rev = max([v for _, v in months] + [1])
    months = [(m, v, int(v * 100 / max_rev)) for m, v in months]

    orders_year = RepairOrder.objects.filter(received_at__year=year)
    top_services = (
        RepairServiceItem.objects.filter(order__in=orders_year)
        .values("service__name").annotate(n=Sum("quantity"), revenue=Sum(F("price") * F("quantity")))
        .order_by("-n")[:10]
    )
    top_parts = (
        RepairPartItem.objects.filter(order__in=orders_year)
        .values("part__name", "part__unit").annotate(n=Sum("quantity"), revenue=Sum(F("price") * F("quantity")))
        .order_by("-n")[:10]
    )
    technicians = (
        User.objects.filter(role=User.Role.TECHNICIAN)
        .annotate(
            total=Count("assigned_orders", filter=Q(assigned_orders__received_at__year=year)),
            done=Count("assigned_orders", filter=Q(
                assigned_orders__received_at__year=year,
                assigned_orders__status__in=[RepairOrder.Status.DONE, RepairOrder.Status.DELIVERED])),
            rating=Avg("assigned_orders__review__rating"),
        )
    )
    by_type = orders_year.values("vehicle__vehicle_type").annotate(n=Count("id"))
    return render(request, "manager/statistics.html", {
        "year": year, "years": range(today.year - 3, today.year + 1),
        "months": months, "year_total": sum(v for _, v, _ in months),
        "order_count": orders_year.count(),
        "top_services": top_services, "top_parts": top_parts, "technicians": technicians,
        "by_type": [(dict(car="Ô tô", motorbike="Xe máy").get(r["vehicle__vehicle_type"]), r["n"]) for r in by_type],
    })
