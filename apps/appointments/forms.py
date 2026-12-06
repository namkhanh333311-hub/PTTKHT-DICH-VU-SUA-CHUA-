from django import forms

from apps.catalog.models import Service
from apps.customers.models import Vehicle


class BookingForm(forms.Form):
    full_name = forms.CharField(label="Họ tên", max_length=150)
    phone = forms.CharField(label="Số điện thoại", max_length=15)
    license_plate = forms.CharField(label="Biển số xe", max_length=20)
    vehicle_type = forms.ChoiceField(label="Loại xe", choices=Vehicle.Type.choices)
    brand = forms.CharField(label="Hãng xe", max_length=50)
    scheduled_at = forms.DateTimeField(
        label="Thời gian hẹn", widget=forms.DateTimeInput(attrs={"type": "datetime-local"})
    )
    services = forms.ModelMultipleChoiceField(
        label="Dịch vụ", queryset=Service.objects.filter(is_active=True),
        required=False, widget=forms.CheckboxSelectMultiple,
    )
    description = forms.CharField(label="Mô tả tình trạng", widget=forms.Textarea, required=False)
