from django.db import models


class ServiceCategory(models.Model):
    name = models.CharField("Tên nhóm", max_length=100, unique=True)

    class Meta:
        verbose_name = "Nhóm dịch vụ"
        verbose_name_plural = "Nhóm dịch vụ"

    def __str__(self):
        return self.name


class Service(models.Model):
    class VehicleType(models.TextChoices):
        CAR = "car", "Ô tô"
        MOTORBIKE = "motorbike", "Xe máy"
        ALL = "all", "Tất cả"

    category = models.ForeignKey(ServiceCategory, on_delete=models.PROTECT, related_name="services")
    name = models.CharField("Tên dịch vụ", max_length=150)
    description = models.TextField("Mô tả", blank=True)
    vehicle_type = models.CharField("Áp dụng cho", max_length=20, choices=VehicleType.choices, default=VehicleType.ALL)
    price = models.DecimalField("Giá công", max_digits=12, decimal_places=0)
    estimated_minutes = models.PositiveIntegerField("Thời gian dự kiến (phút)", default=60)
    warranty_months = models.PositiveSmallIntegerField("Bảo hành (tháng)", default=0)
    is_active = models.BooleanField("Đang áp dụng", default=True)

    class Meta:
        verbose_name = "Dịch vụ"
        verbose_name_plural = "Dịch vụ"
        ordering = ["category", "name"]

    def __str__(self):
        return self.name
