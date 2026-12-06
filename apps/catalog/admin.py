from django.contrib import admin

from .models import Service, ServiceCategory

admin.site.register(ServiceCategory)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "vehicle_type", "price", "warranty_months", "is_active")
    list_filter = ("category", "vehicle_type", "is_active")
    search_fields = ("name",)
