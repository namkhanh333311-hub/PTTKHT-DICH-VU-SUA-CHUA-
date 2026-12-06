from django import forms

from apps.accounts.models import User
from apps.catalog.models import Service
from apps.inventory.models import Part

from .models import ProgressUpdate, RepairOrder, VehiclePhoto

DT_WIDGET = forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")


def technicians():
    return User.objects.filter(role=User.Role.TECHNICIAN, is_active=True)


class ReceiveForm(forms.ModelForm):
    """Tiếp nhận xe."""

    class Meta:
        model = RepairOrder
        fields = ("vehicle", "odometer", "complaint", "technician", "expected_at")
        widgets = {"complaint": forms.Textarea(attrs={"rows": 3}), "expected_at": DT_WIDGET}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["technician"].queryset = technicians()
        self.fields["vehicle"].queryset = self.fields["vehicle"].queryset.select_related("customer")
        self.fields["vehicle"].label_from_instance = lambda v: f"{v.license_plate} – {v.brand} {v.model} ({v.customer.full_name})"
        self.fields["expected_at"].input_formats = ["%Y-%m-%dT%H:%M"]


class OrderInfoForm(forms.ModelForm):
    class Meta:
        model = RepairOrder
        fields = ("diagnosis", "technician", "expected_at")
        widgets = {"diagnosis": forms.Textarea(attrs={"rows": 3}), "expected_at": DT_WIDGET}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["technician"].queryset = technicians()
        self.fields["expected_at"].input_formats = ["%Y-%m-%dT%H:%M"]


class AddServiceForm(forms.Form):
    service = forms.ModelChoiceField(label="Dịch vụ", queryset=Service.objects.filter(is_active=True))
    quantity = forms.IntegerField(label="SL", min_value=1, initial=1)


class AddPartForm(forms.Form):
    part = forms.ModelChoiceField(label="Phụ tùng", queryset=Part.objects.filter(quantity__gt=0))
    quantity = forms.IntegerField(label="SL", min_value=1, initial=1)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["part"].label_from_instance = lambda p: f"{p.name} (còn {p.quantity} {p.unit})"


class ProgressForm(forms.ModelForm):
    class Meta:
        model = ProgressUpdate
        fields = ("percent", "note")
        widgets = {"note": forms.Textarea(attrs={"rows": 2})}

    def clean_percent(self):
        value = self.cleaned_data["percent"]
        if value > 100:
            raise forms.ValidationError("Tối đa 100%.")
        return value


class PhotoForm(forms.ModelForm):
    class Meta:
        model = VehiclePhoto
        fields = ("image", "note")
