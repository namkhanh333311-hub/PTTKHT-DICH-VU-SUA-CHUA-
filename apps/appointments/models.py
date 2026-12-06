from django.db import models

from apps.catalog.models import Service
from apps.customers.models import Customer, Vehicle


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Chờ xác nhận"
        CONFIRMED = "confirmed", "Đã xác nhận"
        ARRIVED = "arrived", "Đã đến"
        CANCELLED = "cancelled", "Đã hủy"

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="appointments")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Xe")
    services = models.ManyToManyField(Service, blank=True, verbose_name="Dịch vụ quan tâm")
    scheduled_at = models.DateTimeField("Thời gian hẹn")
    description = models.TextField("Mô tả tình trạng", blank=True)
    status = models.CharField("Trạng thái", max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Lịch hẹn"
        verbose_name_plural = "Lịch hẹn"
        ordering = ["scheduled_at"]

    def __str__(self):
        return f"{self.customer} - {self.scheduled_at:%d/%m/%Y %H:%M}"
