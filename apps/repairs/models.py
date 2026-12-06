from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.appointments.models import Appointment
from apps.catalog.models import Service
from apps.customers.models import Vehicle
from apps.inventory.models import Part


class RepairOrder(models.Model):
    """Phiếu tiếp nhận / sửa chữa."""

    class Status(models.TextChoices):
        RECEIVED = "received", "Đã tiếp nhận"
        QUOTED = "quoted", "Đã báo giá"
        APPROVED = "approved", "Khách đồng ý"
        IN_PROGRESS = "in_progress", "Đang sửa"
        DONE = "done", "Hoàn thành"
        DELIVERED = "delivered", "Đã giao xe"
        CANCELLED = "cancelled", "Đã hủy"

    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name="repair_orders")
    appointment = models.OneToOneField(Appointment, on_delete=models.SET_NULL, null=True, blank=True)
    advisor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="advised_orders",
        verbose_name="Cố vấn dịch vụ",
    )
    technician = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="assigned_orders", verbose_name="Kỹ thuật viên",
    )
    odometer = models.PositiveIntegerField("Số km", null=True, blank=True)
    complaint = models.TextField("Yêu cầu / tình trạng khách báo")
    diagnosis = models.TextField("Chẩn đoán", blank=True)
    status = models.CharField("Trạng thái", max_length=20, choices=Status.choices, default=Status.RECEIVED)
    received_at = models.DateTimeField("Ngày nhận", auto_now_add=True)
    expected_at = models.DateTimeField("Dự kiến giao", null=True, blank=True)
    completed_at = models.DateTimeField("Ngày hoàn thành", null=True, blank=True)
    delivered_at = models.DateTimeField("Ngày giao xe", null=True, blank=True)

    class Meta:
        verbose_name = "Phiếu sửa chữa"
        verbose_name_plural = "Phiếu sửa chữa"
        ordering = ["-received_at"]

    def __str__(self):
        return f"SC{self.pk:05d} - {self.vehicle.license_plate}"

    @property
    def code(self):
        return f"SC{self.pk:05d}"

    @property
    def customer(self):
        return self.vehicle.customer

    @property
    def service_total(self):
        return sum(i.total for i in self.service_items.all())

    @property
    def part_total(self):
        return sum(i.total for i in self.part_items.all())

    @property
    def total(self):
        return self.service_total + self.part_total

    @property
    def progress(self):
        last = self.progress_updates.first()
        if self.status in (self.Status.DONE, self.Status.DELIVERED):
            return 100
        return last.percent if last else 0

    @property
    def items_editable(self):
        """Chỉ được sửa hạng mục khi chưa hoàn thành và chưa lập hóa đơn."""
        return self.status in (
            self.Status.RECEIVED, self.Status.QUOTED, self.Status.APPROVED, self.Status.IN_PROGRESS
        ) and not hasattr(self, "invoice")


class VehiclePhoto(models.Model):
    order = models.ForeignKey(RepairOrder, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField("Ảnh", upload_to="vehicle_photos/%Y/%m/")
    note = models.CharField("Ghi chú", max_length=255, blank=True)
    uploaded_at = models.DateTimeField(default=timezone.now)


class RepairServiceItem(models.Model):
    order = models.ForeignKey(RepairOrder, on_delete=models.CASCADE, related_name="service_items")
    service = models.ForeignKey(Service, on_delete=models.PROTECT, verbose_name="Dịch vụ")
    price = models.DecimalField("Đơn giá", max_digits=12, decimal_places=0)
    quantity = models.PositiveIntegerField("Số lượng", default=1)

    @property
    def total(self):
        return self.price * self.quantity


class RepairPartItem(models.Model):
    order = models.ForeignKey(RepairOrder, on_delete=models.CASCADE, related_name="part_items")
    part = models.ForeignKey(Part, on_delete=models.PROTECT, verbose_name="Phụ tùng")
    price = models.DecimalField("Đơn giá", max_digits=12, decimal_places=0)
    quantity = models.PositiveIntegerField("Số lượng", default=1)

    @property
    def total(self):
        return self.price * self.quantity


class ProgressUpdate(models.Model):
    """Cập nhật tiến độ sửa chữa của kỹ thuật viên."""
    order = models.ForeignKey(RepairOrder, on_delete=models.CASCADE, related_name="progress_updates")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    note = models.TextField("Nội dung")
    percent = models.PositiveSmallIntegerField("Tiến độ (%)", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
