from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER = "customer", "Khách hàng"
        ADVISOR = "advisor", "Cố vấn dịch vụ"
        TECHNICIAN = "technician", "Kỹ thuật viên"
        MANAGER = "manager", "Quản lý"

    role = models.CharField("Vai trò", max_length=20, choices=Role.choices, default=Role.CUSTOMER)
    phone = models.CharField("Số điện thoại", max_length=15, blank=True)

    def get_full_name(self):
        """Tên kiểu Việt Nam: Họ + Tên."""
        return f"{self.last_name} {self.first_name}".strip()

    @property
    def is_staff_member(self):
        return self.role != self.Role.CUSTOMER

    def __str__(self):
        return self.get_full_name() or self.username


class StaffProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="staff_profile")
    position = models.CharField("Chức vụ", max_length=100, blank=True)
    hired_date = models.DateField("Ngày vào làm", null=True, blank=True)
    skills = models.TextField("Chuyên môn", blank=True)
    is_active = models.BooleanField("Đang làm việc", default=True)

    class Meta:
        verbose_name = "Hồ sơ nhân viên"
        verbose_name_plural = "Hồ sơ nhân viên"

    def __str__(self):
        return f"{self.user} - {self.position}"
