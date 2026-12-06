from django import forms

from .models import Service, ServiceCategory


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ("category", "name", "description", "vehicle_type", "price",
                  "estimated_minutes", "warranty_months", "is_active")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class CategoryForm(forms.ModelForm):
    class Meta:
        model = ServiceCategory
        fields = ("name",)
