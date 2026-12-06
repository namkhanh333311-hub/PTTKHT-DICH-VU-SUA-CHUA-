from decimal import Decimal

from django import template

register = template.Library()

BADGE = {
    # phiếu sửa chữa
    "received": "gray", "quoted": "yellow", "approved": "blue", "in_progress": "blue",
    "done": "green", "delivered": "green", "cancelled": "red",
    # lịch hẹn
    "pending": "yellow", "confirmed": "blue", "arrived": "green",
    # hóa đơn
    "unpaid": "red", "partial": "yellow", "paid": "green",
    # bảo hành
    "accepted": "green", "rejected": "red",
}


@register.filter
def vnd(value):
    """1234567 -> '1.234.567 đ'"""
    try:
        value = Decimal(value or 0)
    except Exception:
        return value
    return f"{value:,.0f}".replace(",", ".") + " đ"


@register.simple_tag
def badge(obj, field="status"):
    from django.utils.html import format_html
    value = getattr(obj, field)
    label = getattr(obj, f"get_{field}_display")()
    return format_html('<span class="badge badge-{}">{}</span>', BADGE.get(value, "gray"), label)


@register.filter
def stars(value):
    try:
        n = round(float(value or 0))
    except (TypeError, ValueError):
        n = 0
    return "★" * n + "☆" * (5 - n)
