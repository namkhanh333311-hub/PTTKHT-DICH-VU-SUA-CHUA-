"""Nghiệp vụ của phiếu sửa chữa: trừ / hoàn kho, chuyển trạng thái, giao xe."""
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from apps.inventory.models import Part
from apps.warranty.models import Warranty

from .models import RepairOrder, RepairPartItem

S = RepairOrder.Status

# Trạng thái hiện tại -> các trạng thái được phép chuyển tới
TRANSITIONS = {
    S.RECEIVED: [S.QUOTED, S.CANCELLED],
    S.QUOTED: [S.APPROVED, S.CANCELLED],
    S.APPROVED: [S.IN_PROGRESS, S.CANCELLED],
    S.IN_PROGRESS: [S.DONE],
    S.DONE: [S.DELIVERED],
    S.DELIVERED: [],
    S.CANCELLED: [],
}


@transaction.atomic
def add_part(order, part, quantity, price=None):
    """Thêm phụ tùng vào phiếu và trừ tồn kho."""
    part = Part.objects.select_for_update().get(pk=part.pk)
    if part.quantity < quantity:
        raise ValidationError(f"Không đủ hàng: {part.name} chỉ còn {part.quantity} {part.unit}.")
    Part.objects.filter(pk=part.pk).update(quantity=F("quantity") - quantity)
    return RepairPartItem.objects.create(
        order=order, part=part, quantity=quantity, price=part.sale_price if price is None else price
    )


@transaction.atomic
def remove_part(item):
    """Xóa phụ tùng khỏi phiếu và hoàn lại kho."""
    Part.objects.filter(pk=item.part_id).update(quantity=F("quantity") + item.quantity)
    item.delete()


@transaction.atomic
def change_status(order, new_status):
    if new_status not in TRANSITIONS[order.status]:
        raise ValidationError(
            f"Không thể chuyển từ “{order.get_status_display()}” sang “{S(new_status).label}”."
        )
    if new_status == S.QUOTED and not (order.service_items.exists() or order.part_items.exists()):
        raise ValidationError("Phải thêm ít nhất một dịch vụ hoặc phụ tùng trước khi báo giá.")
    if new_status == S.IN_PROGRESS and not order.technician_id:
        raise ValidationError("Chưa phân công kỹ thuật viên.")
    if new_status == S.DELIVERED:
        invoice = getattr(order, "invoice", None)
        if invoice is None or invoice.status != invoice.Status.PAID:
            raise ValidationError("Khách chưa thanh toán đủ hóa đơn, chưa thể giao xe.")

    if new_status == S.CANCELLED:
        for item in order.part_items.all():
            remove_part(item)
    if new_status == S.DONE:
        order.completed_at = timezone.now()
    if new_status == S.DELIVERED:
        order.delivered_at = timezone.now()
        create_warranties(order)

    order.status = new_status
    order.save()
    return order


def create_warranties(order):
    """Tạo phiếu bảo hành cho các hạng mục có thời hạn bảo hành."""
    today = timezone.localdate()
    items = [(i.service.name, i.service.warranty_months) for i in order.service_items.select_related("service")]
    items += [(i.part.name, i.part.warranty_months) for i in order.part_items.select_related("part")]
    for name, months in items:
        if months:
            Warranty.objects.get_or_create(
                order=order, item_description=name,
                defaults={"start_date": today, "end_date": today + timedelta(days=30 * months)},
            )
