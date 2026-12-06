from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.decorators import role_required
from apps.customers.models import Customer, Vehicle
from apps.customers.utils import get_customer

from .forms import BookingForm, CustomerBookingForm
from .models import Appointment


def book(request):
    customer = getattr(request.user, "customer", None) if request.user.is_authenticated else None
    if customer and not customer.vehicles.exists():
        messages.info(request, "Bạn cần thêm xe trước khi đặt lịch.")
        return redirect("customers:my_vehicles")

    if customer:
        form = CustomerBookingForm(request.POST or None, customer=customer)
    else:
        form = BookingForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        if customer:
            vehicle = d["vehicle"]
        else:
            customer, _ = Customer.objects.get_or_create(
                phone=d["phone"].strip(), defaults={"full_name": d["full_name"]}
            )
            vehicle, _ = Vehicle.objects.get_or_create(
                license_plate=d["license_plate"].strip().upper(),
                defaults={"customer": customer, "vehicle_type": d["vehicle_type"], "brand": d["brand"]},
            )
        appt = Appointment.objects.create(
            customer=customer, vehicle=vehicle,
            scheduled_at=d["scheduled_at"], description=d["description"],
        )
        appt.services.set(d["services"])
        messages.success(request, "Đặt lịch thành công! Garage sẽ liên hệ để xác nhận.")
        if request.user.is_authenticated and getattr(request.user, "customer", None):
            return redirect("appointments:mine")
        return redirect("public:home")
    return render(request, "public/booking.html", {"form": form})


@login_required
def my_appointments(request):
    customer = get_customer(request.user)
    items = customer.appointments.select_related("vehicle").prefetch_related("services").order_by("-scheduled_at")
    return render(request, "customer/appointments.html", {"appointments": items})


@login_required
@require_POST
def cancel_mine(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, customer=get_customer(request.user))
    if appt.status in (Appointment.Status.PENDING, Appointment.Status.CONFIRMED):
        appt.status = Appointment.Status.CANCELLED
        appt.save(update_fields=["status"])
        messages.success(request, "Đã hủy lịch hẹn.")
    return redirect("appointments:mine")


@role_required("advisor")
def appointment_list(request):
    items = Appointment.objects.select_related("customer", "vehicle").prefetch_related("services")
    status = request.GET.get("status", "")
    day = request.GET.get("ngay", "")
    if status:
        items = items.filter(status=status)
    if day:
        try:
            items = items.filter(scheduled_at__date=datetime.strptime(day, "%Y-%m-%d").date())
        except ValueError:
            pass
    elif not status:
        # mặc định: lịch từ hôm nay trở đi
        items = items.filter(scheduled_at__date__gte=timezone.localdate())
    return render(request, "advisor/appointments.html", {
        "appointments": items, "status": status, "day": day, "statuses": Appointment.Status.choices,
    })


@role_required("advisor")
@require_POST
def set_status(request, pk, status):
    appt = get_object_or_404(Appointment, pk=pk)
    allowed = {
        "confirmed": [Appointment.Status.PENDING],
        "cancelled": [Appointment.Status.PENDING, Appointment.Status.CONFIRMED],
    }
    if status in allowed and appt.status in allowed[status]:
        appt.status = status
        appt.save(update_fields=["status"])
        messages.success(request, f"Lịch hẹn: {appt.get_status_display()}.")
    else:
        messages.error(request, "Không thể đổi trạng thái lịch hẹn này.")
    return redirect(request.POST.get("next") or "appointments:list")
