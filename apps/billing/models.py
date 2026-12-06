from django.conf import settings
from django.db import models

from apps.repairs.models import RepairOrder


class Invoice(models.Model):
    class Status(models.TextChoices):
        UNPAID = "unpaid", "Chưa thanh toán"
        PARTIAL = "partial", "Thanh toán một phần"
        PAID = "paid", "Đã thanh toán"

    order = models.OneToOneField(RepairOrder, on_delete=models.PROTECT, related_name="invoice")
    subtotal = models.DecimalField("Tạm tính", max_digits=14, decimal_places=0)
    discount = models.DecimalField("Giảm giá", max_digits=14, decimal_places=0, default=0)
    vat_percent = models.DecimalField("VAT (%)", max_digits=4, decimal_places=1, default=0)
    status = models.CharField("Trạng thái", max_length=20, choices=Status.choices, default=Status.UNPAID)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Hóa đơn"
        verbose_name_plural = "Hóa đơn"
        ordering = ["-created_at"]

    def __str__(self):
        return f"HD{self.pk:05d}"

    @property
    def total(self):
        after = self.subtotal - self.discount
        return after + after * self.vat_percent / 100

    @property
    def paid_amount(self):
        return sum(p.amount for p in self.payments.all())


class Payment(models.Model):
    class Method(models.TextChoices):
        CASH = "cash", "Tiền mặt"
        TRANSFER = "transfer", "Chuyển khoản"
        CARD = "card", "Thẻ"

    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField("Số tiền", max_digits=14, decimal_places=0)
    method = models.CharField("Hình thức", max_length=20, choices=Method.choices, default=Method.CASH)
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    paid_at = models.DateTimeField(auto_now_add=True)
