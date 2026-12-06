from django import forms
from django.utils import timezone

from apps.catalog.models import Service
from apps.customers.models import Vehicle


class _BaseBookingForm(forms.Form):
    scheduled_at = forms.DateTimeField(
        label="Thời gian hẹn", widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        input_formats=["%Y-%m-%dT%H:%M"],
    )
    services = forms.ModelMultipleChoiceField(
        label="Dịch vụ quan tâm", queryset=Service.objects.filter(is_active=True),
        required=False, widget=forms.CheckboxSelectMultiple,
    )
    description = forms.CharField(
        label="Mô tả tình trạng xe", widget=forms.Textarea(attrs={"rows": 3}), required=False
    )

    def clean_scheduled_at(self):
        value = self.cleaned_data["scheduled_at"]
        if value < timezone.now():
            raise forms.ValidationError("Thời gian hẹn phải ở tương lai.")
        if not 7 <= timezone.localtime(value).hour < 18:
            raise forms.ValidationError("Garage làm việc từ 7:00 đến 18:00.")
        return value


class BookingForm(_BaseBookingForm):
    """Đặt lịch cho khách chưa đăng nhập."""
    full_name = forms.CharField(label="Họ tên", max_length=150)
    phone = forms.CharField(label="Số điện thoại", max_length=15)
    license_plate = forms.CharField(label="Biển số xe", max_length=20)
    vehicle_type = forms.ChoiceField(label="Loại xe", choices=Vehicle.Type.choices)
    brand = forms.CharField(label="Hãng xe", max_length=50)

    field_order = ["full_name", "phone", "license_plate", "vehicle_type", "brand",
                   "scheduled_at", "services", "description"]


class CustomerBookingForm(_BaseBookingForm):
    """Đặt lịch cho khách đã đăng nhập: chọn xe có sẵn."""
    vehicle = forms.ModelChoiceField(label="Xe", queryset=Vehicle.objects.none())

    field_order = ["vehicle", "scheduled_at", "services", "description"]

    def __init__(self, *args, customer=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["vehicle"].queryset = customer.vehicles.all()
