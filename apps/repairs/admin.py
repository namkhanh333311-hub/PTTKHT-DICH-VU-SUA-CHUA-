from django.contrib import admin

from .models import ProgressUpdate, RepairOrder, RepairPartItem, RepairServiceItem, VehiclePhoto


class ServiceItemInline(admin.TabularInline):
    model = RepairServiceItem
    extra = 0


class PartItemInline(admin.TabularInline):
    model = RepairPartItem
    extra = 0


class PhotoInline(admin.TabularInline):
    model = VehiclePhoto
    extra = 0


class ProgressInline(admin.TabularInline):
    model = ProgressUpdate
    extra = 0


@admin.register(RepairOrder)
class RepairOrderAdmin(admin.ModelAdmin):
    list_display = ("__str__", "advisor", "technician", "status", "received_at")
    list_filter = ("status",)
    search_fields = ("vehicle__license_plate",)
    inlines = [ServiceItemInline, PartItemInline, PhotoInline, ProgressInline]
