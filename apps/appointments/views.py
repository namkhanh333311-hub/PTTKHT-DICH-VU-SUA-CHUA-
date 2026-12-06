from django.contrib import messages
from django.shortcuts import redirect, render

from apps.accounts.decorators import role_required
from apps.customers.models import Customer, Vehicle

from .forms import BookingForm
from .models import Appointment


def book(request):
    form = BookingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        customer, _ = Customer.objects.get_or_create(
            phone=d["phone"], defaults={"full_name": d["full_name"]}
        )
        vehicle, _ = Vehicle.objects.get_or_create(
            license_plate=d["license_plate"].upper(),
            defaults={"customer": customer, "vehicle_type": d["vehicle_type"], "brand": d["brand"]},
        )
        appt = Appointment.objects.create(
            customer=customer, vehicle=vehicle,
            scheduled_at=d["scheduled_at"], description=d["description"],
        )
        appt.services.set(d["services"])
        messages.success(request, "Đặt lịch thành công! Chúng tôi sẽ liên hệ xác nhận.")
        return redirect("public:home")
    return render(request, "public/booking.html", {"form": form})


@role_required("advisor")
def appointment_list(request):
    items = Appointment.objects.select_related("customer", "vehicle")
    return render(request, "advisor/appointments.html", {"appointments": items})
