from decimal import ROUND_HALF_UP, Decimal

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
    def code(self):
        return f"HD{self.pk:05d}"

    @property
    def vat_amount(self):
        after = self.subtotal - self.discount
        return (after * self.vat_percent / 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    @property
    def total(self):
        return self.subtotal - self.discount + self.vat_amount

    @property
    def paid_amount(self):
        return sum((p.amount for p in self.payments.all()), Decimal("0"))

    @property
    def remaining(self):
        return max(self.total - self.paid_amount, Decimal("0"))

    def refresh_status(self):
        paid = self.paid_amount
        if paid <= 0:
            self.status = self.Status.UNPAID
        elif paid < self.total:
            self.status = self.Status.PARTIAL
        else:
            self.status = self.Status.PAID
        self.save(update_fields=["status"])


class Payment(models.Model):
    class Method(models.TextChoices):
        CASH = "cash", "Tiền mặt"
        TRANSFER = "transfer", "Chuyển khoản"
        CARD = "card", "Thẻ"

    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField("Số tiền", max_digits=14, decimal_places=0)
    method = models.CharField("Hình thức", max_length=20, choices=Method.choices, default=Method.CASH)
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    note = models.CharField("Ghi chú", max_length=255, blank=True)
    paid_at = models.DateTimeField("Thời gian", auto_now_add=True)

    class Meta:
        verbose_name = "Thanh toán"
        verbose_name_plural = "Thanh toán"
        ordering = ["paid_at"]
