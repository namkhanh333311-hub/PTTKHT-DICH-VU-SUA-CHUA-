from django import forms

from .models import Invoice, Payment


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ("discount", "vat_percent")

    def __init__(self, *args, subtotal=0, **kwargs):
        super().__init__(*args, **kwargs)
        self.subtotal = subtotal

    def clean_discount(self):
        value = self.cleaned_data["discount"]
        if value < 0 or value > self.subtotal:
            raise forms.ValidationError("Giảm giá phải từ 0 đến tổng tiền.")
        return value


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ("amount", "method", "note")

    def __init__(self, *args, remaining=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.remaining = remaining
        if remaining is not None:
            self.fields["amount"].initial = remaining

    def clean_amount(self):
        value = self.cleaned_data["amount"]
        if value <= 0:
            raise forms.ValidationError("Số tiền phải lớn hơn 0.")
        if self.remaining is not None and value > self.remaining:
            raise forms.ValidationError(f"Số tiền vượt quá số còn phải thu ({self.remaining:,.0f} đ).")
        return value
