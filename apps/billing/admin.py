from django.contrib import admin

from .models import Invoice, Payment


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("__str__", "order", "subtotal", "discount", "status", "created_at")
    list_filter = ("status",)
    inlines = [PaymentInline]
