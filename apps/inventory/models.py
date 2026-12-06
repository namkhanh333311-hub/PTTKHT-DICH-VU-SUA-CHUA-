from django.conf import settings
from django.db import models


class Supplier(models.Model):
    name = models.CharField("Nhà cung cấp", max_length=150)
    phone = models.CharField("Số điện thoại", max_length=15, blank=True)
    address = models.CharField("Địa chỉ", max_length=255, blank=True)

    class Meta:
        verbose_name = "Nhà cung cấp"
        verbose_name_plural = "Nhà cung cấp"

    def __str__(self):
        return self.name


class Part(models.Model):
    code = models.CharField("Mã phụ tùng", max_length=30, unique=True)
    name = models.CharField("Tên phụ tùng", max_length=150)
    unit = models.CharField("Đơn vị", max_length=20, default="cái")
    sale_price = models.DecimalField("Giá bán", max_digits=12, decimal_places=0)
    quantity = models.IntegerField("Tồn kho", default=0)
    min_quantity = models.IntegerField("Tồn tối thiểu", default=5)
    warranty_months = models.PositiveSmallIntegerField("Bảo hành (tháng)", default=0)

    class Meta:
        verbose_name = "Phụ tùng"
        verbose_name_plural = "Phụ tùng"
        ordering = ["name"]

    @property
    def is_low_stock(self):
        return self.quantity <= self.min_quantity

    def __str__(self):
        return f"{self.code} - {self.name}"


class StockReceipt(models.Model):
    """Phiếu nhập kho."""
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="receipts", verbose_name="Nhà cung cấp")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    note = models.TextField("Ghi chú", blank=True)

    class Meta:
        verbose_name = "Phiếu nhập kho"
        verbose_name_plural = "Phiếu nhập kho"
        ordering = ["-created_at"]

    def __str__(self):
        return f"PN{self.pk:05d}"

    @property
    def total(self):
        return sum(i.total for i in self.items.all())


class StockReceiptItem(models.Model):
    receipt = models.ForeignKey(StockReceipt, on_delete=models.CASCADE, related_name="items")
    part = models.ForeignKey(Part, on_delete=models.PROTECT, verbose_name="Phụ tùng")
    quantity = models.PositiveIntegerField("Số lượng")
    unit_cost = models.DecimalField("Giá nhập", max_digits=12, decimal_places=0)

    @property
    def total(self):
        return self.quantity * self.unit_cost
