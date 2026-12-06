from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("customer", "vehicle", "scheduled_at", "status")
    list_filter = ("status",)
    filter_horizontal = ("services",)
