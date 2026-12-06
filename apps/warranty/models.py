from django.db import models
from django.utils import timezone

from apps.repairs.models import RepairOrder


class Warranty(models.Model):
    order = models.ForeignKey(RepairOrder, on_delete=models.CASCADE, related_name="warranties")
    item_description = models.CharField("Hạng mục bảo hành", max_length=255)
    start_date = models.DateField("Ngày bắt đầu")
    end_date = models.DateField("Ngày hết hạn")
    max_km = models.PositiveIntegerField("Giới hạn km", null=True, blank=True)

    class Meta:
        verbose_name = "Bảo hành"
        verbose_name_plural = "Bảo hành"

    def __str__(self):
        return f"{self.item_description} ({self.order})"

    @property
    def is_valid(self):
        return self.end_date >= timezone.localdate()


class WarrantyClaim(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Chờ xử lý"
        ACCEPTED = "accepted", "Chấp nhận"
        REJECTED = "rejected", "Từ chối"

    warranty = models.ForeignKey(Warranty, on_delete=models.CASCADE, related_name="claims")
    description = models.TextField("Mô tả lỗi")
    status = models.CharField("Trạng thái", max_length=20, choices=Status.choices, default=Status.PENDING)
    response = models.TextField("Phản hồi của garage", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Yêu cầu bảo hành"
        verbose_name_plural = "Yêu cầu bảo hành"
        ordering = ["-created_at"]


class Review(models.Model):
    order = models.OneToOneField(RepairOrder, on_delete=models.CASCADE, related_name="review")
    rating = models.PositiveSmallIntegerField("Số sao", choices=[(i, f"{i} sao") for i in range(1, 6)])
    comment = models.TextField("Nhận xét", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Đánh giá"
        verbose_name_plural = "Đánh giá"
