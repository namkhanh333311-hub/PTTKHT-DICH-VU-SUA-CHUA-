from django.conf import settings
from django.db import models


class Customer(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="customer",
    )
    full_name = models.CharField("Họ tên", max_length=150)
    phone = models.CharField("Số điện thoại", max_length=15, unique=True)
    email = models.EmailField(blank=True)
    address = models.CharField("Địa chỉ", max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Khách hàng"
        verbose_name_plural = "Khách hàng"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.phone})"


class Vehicle(models.Model):
    class Type(models.TextChoices):
        CAR = "car", "Ô tô"
        MOTORBIKE = "motorbike", "Xe máy"

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="vehicles")
    license_plate = models.CharField("Biển số", max_length=20, unique=True)
    vehicle_type = models.CharField("Loại xe", max_length=20, choices=Type.choices)
    brand = models.CharField("Hãng", max_length=50)
    model = models.CharField("Dòng xe", max_length=50, blank=True)
    year = models.PositiveSmallIntegerField("Năm sản xuất", null=True, blank=True)
    color = models.CharField("Màu", max_length=30, blank=True)
    vin = models.CharField("Số khung", max_length=50, blank=True)

    class Meta:
        verbose_name = "Xe"
        verbose_name_plural = "Xe"

    def __str__(self):
        return f"{self.license_plate} - {self.brand} {self.model}"
