from django import forms

from .models import Part, StockReceipt, StockReceiptItem, Supplier


class PartForm(forms.ModelForm):
    class Meta:
        model = Part
        fields = ("code", "name", "unit", "sale_price", "min_quantity", "warranty_months")


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ("name", "phone", "address")


class StockReceiptForm(forms.ModelForm):
    class Meta:
        model = StockReceipt
        fields = ("supplier", "note")
        widgets = {"note": forms.Textarea(attrs={"rows": 2})}


ReceiptItemFormSet = forms.inlineformset_factory(
    StockReceipt, StockReceiptItem, fields=("part", "quantity", "unit_cost"),
    extra=5, can_delete=False, min_num=1, validate_min=True,
)
