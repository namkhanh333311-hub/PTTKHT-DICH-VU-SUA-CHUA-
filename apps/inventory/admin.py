from django.contrib import admin

from .models import Part, StockReceipt, StockReceiptItem, Supplier

admin.site.register(Supplier)


@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "unit", "sale_price", "quantity", "min_quantity")
    search_fields = ("code", "name")


class StockReceiptItemInline(admin.TabularInline):
    model = StockReceiptItem
    extra = 1


@admin.register(StockReceipt)
class StockReceiptAdmin(admin.ModelAdmin):
    list_display = ("__str__", "supplier", "created_by", "created_at")
    inlines = [StockReceiptItemInline]
