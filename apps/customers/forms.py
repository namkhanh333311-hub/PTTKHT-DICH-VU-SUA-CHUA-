from django import forms

from .models import Customer, Vehicle


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ("full_name", "phone", "email", "address")


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ("license_plate", "vehicle_type", "brand", "model", "year", "color", "vin")

    def clean_license_plate(self):
        return self.cleaned_data["license_plate"].strip().upper()
