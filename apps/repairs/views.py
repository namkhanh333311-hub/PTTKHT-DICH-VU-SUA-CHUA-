from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.decorators import role_required
from apps.appointments.models import Appointment
from apps.customers.utils import get_customer

from . import services
from .forms import AddPartForm, AddServiceForm, OrderInfoForm, PhotoForm, ProgressForm, ReceiveForm
from .models import RepairOrder, RepairPartItem, RepairServiceItem

S = RepairOrder.Status
ADVISOR_STATUSES = {S.QUOTED, S.APPROVED, S.CANCELLED, S.DELIVERED}
TECH_STATUSES = {S.IN_PROGRESS, S.DONE}


def _is_advisor(user):
    return user.is_superuser or user.role in ("advisor", "manager")


def _can_work(user, order):
    """Cố vấn/quản lý hoặc KTV được giao phiếu này."""
    return _is_advisor(user) or (user.role == "technician" and order.technician_id == user.id)


def _get_order(pk):
    return get_object_or_404(
        RepairOrder.objects.select_related("vehicle__customer", "advisor", "technician"), pk=pk
    )


# ---------- Danh sách ----------


@role_required("advisor")
def order_list(request):
    orders = RepairOrder.objects.select_related("vehicle__customer", "technician")
    status = request.GET.get("status", "")
    q = request.GET.get("q", "").strip()
    if status:
        orders = orders.filter(status=status)
    if q:
        orders = orders.filter(
            Q(vehicle__license_plate__icontains=q) | Q(vehicle__customer__full_name__icontains=q)
            | Q(vehicle__customer__phone__icontains=q)
        )
    return render(request, "advisor/repair_orders.html", {
        "orders": orders, "status": status, "q": q, "statuses": S.choices,
    })


@role_required("technician")
def my_tasks(request):
    orders = RepairOrder.objects.filter(technician=request.user).select_related("vehicle")
    active = orders.filter(status__in=[S.APPROVED, S.IN_PROGRESS, S.RECEIVED, S.QUOTED])
    finished = orders.filter(status__in=[S.DONE, S.DELIVERED])[:10]
    return render(request, "technician/my_tasks.html", {"orders": active, "finished": finished})


# ---------- Tiếp nhận ----------


@role_required("advisor")
def order_create(request):
    initial = {}
    appointment = None
    if request.GET.get("lich_hen"):
        appointment = get_object_or_404(Appointment, pk=request.GET["lich_hen"])
        initial = {"vehicle": appointment.vehicle_id, "complaint": appointment.description or "Theo lịch hẹn"}
    elif request.GET.get("xe"):
        initial = {"vehicle": request.GET["xe"]}

    form = ReceiveForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        order = form.save(commit=False)
        order.advisor = request.user
        if appointment and not hasattr(appointment, "repairorder"):
            order.appointment = appointment
        order.save()
        if appointment:
            appointment.status = Appointment.Status.ARRIVED
            appointment.save(update_fields=["status"])
            for svc in appointment.services.all():
                order.service_items.create(service=svc, price=svc.price)
        messages.success(request, f"Đã tiếp nhận xe, tạo phiếu {order.code}.")
        return redirect("repairs:detail", order.pk)
    return render(request, "advisor/receive.html", {"form": form, "appointment": appointment})


# ---------- Chi tiết phiếu (nhân viên) ----------


@login_required
def order_detail(request, pk):
    order = _get_order(pk)
    user = request.user
    if user.role == "customer" and not user.is_superuser:
        return redirect("repairs:customer_detail", pk)
    if not (_is_advisor(user) or user.role == "technician"):
        raise PermissionDenied
    is_advisor = _is_advisor(user)
    next_statuses = [s for s in services.TRANSITIONS[order.status]
                     if (is_advisor and s in ADVISOR_STATUSES) or (_can_work(user, order) and s in TECH_STATUSES)]
    return render(request, "technician/order_detail.html", {
        "order": order,
        "is_advisor": is_advisor,
        "can_work": _can_work(user, order),
        "next_statuses": [(s, S(s).label) for s in next_statuses],
        "info_form": OrderInfoForm(instance=order),
        "service_form": AddServiceForm(),
        "part_form": AddPartForm(),
        "progress_form": ProgressForm(),
        "photo_form": PhotoForm(),
    })


@role_required("advisor", "technician")
@require_POST
def update_info(request, pk):
    order = _get_order(pk)
    if not _can_work(request.user, order):
        raise PermissionDenied
    form = OrderInfoForm(request.POST, instance=order)
    if not _is_advisor(request.user):
        form.fields.pop("technician")  # KTV không tự đổi người được giao
    if form.is_valid():
        form.save()
        messages.success(request, "Đã cập nhật thông tin phiếu.")
    else:
        messages.error(request, "Thông tin không hợp lệ.")
    return redirect("repairs:detail", pk)


@role_required("advisor")
@require_POST
def add_service(request, pk):
    order = _get_order(pk)
    form = AddServiceForm(request.POST)
    if not order.items_editable:
        messages.error(request, "Phiếu đã khóa, không thể sửa hạng mục.")
    elif form.is_valid():
        svc = form.cleaned_data["service"]
        order.service_items.create(service=svc, price=svc.price, quantity=form.cleaned_data["quantity"])
        messages.success(request, f"Đã thêm dịch vụ {svc.name}.")
    return redirect("repairs:detail", pk)


@role_required("advisor")
@require_POST
def remove_service(request, pk, item_id):
    order = _get_order(pk)
    if order.items_editable:
        get_object_or_404(RepairServiceItem, pk=item_id, order=order).delete()
        messages.success(request, "Đã xóa dịch vụ.")
    return redirect("repairs:detail", pk)


@role_required("advisor")
@require_POST
def add_part(request, pk):
    order = _get_order(pk)
    form = AddPartForm(request.POST)
    if not order.items_editable:
        messages.error(request, "Phiếu đã khóa, không thể sửa hạng mục.")
    elif form.is_valid():
        try:
            services.add_part(order, form.cleaned_data["part"], form.cleaned_data["quantity"])
            messages.success(request, "Đã thêm phụ tùng (đã trừ tồn kho).")
        except ValidationError as e:
            messages.error(request, e.messages[0])
    return redirect("repairs:detail", pk)


@role_required("advisor")
@require_POST
def remove_part(request, pk, item_id):
    order = _get_order(pk)
    if order.items_editable:
        services.remove_part(get_object_or_404(RepairPartItem, pk=item_id, order=order))
        messages.success(request, "Đã xóa phụ tùng (đã hoàn kho).")
    return redirect("repairs:detail", pk)


@role_required("advisor", "technician")
@require_POST
def change_status(request, pk, status):
    order = _get_order(pk)
    user = request.user
    allowed = (status in ADVISOR_STATUSES and _is_advisor(user)) or (status in TECH_STATUSES and _can_work(user, order))
    if not allowed:
        raise PermissionDenied
    try:
        services.change_status(order, status)
        messages.success(request, f"Phiếu {order.code}: {order.get_status_display()}.")
    except ValidationError as e:
        messages.error(request, e.messages[0])
    return redirect("repairs:detail", pk)


@role_required("advisor", "technician")
@require_POST
def add_progress(request, pk):
    order = _get_order(pk)
    if not _can_work(request.user, order):
        raise PermissionDenied
    form = ProgressForm(request.POST)
    if form.is_valid():
        update = form.save(commit=False)
        update.order = order
        update.author = request.user
        update.save()
        if order.status == S.APPROVED and order.technician_id:
            services.change_status(order, S.IN_PROGRESS)
        messages.success(request, "Đã cập nhật tiến độ.")
    else:
        messages.error(request, "Tiến độ không hợp lệ.")
    return redirect("repairs:detail", pk)


@role_required("advisor", "technician")
@require_POST
def add_photo(request, pk):
    order = _get_order(pk)
    form = PhotoForm(request.POST, request.FILES)
    if form.is_valid():
        photo = form.save(commit=False)
        photo.order = order
        photo.save()
        messages.success(request, "Đã tải ảnh lên.")
    else:
        messages.error(request, "Ảnh không hợp lệ.")
    return redirect("repairs:detail", pk)


@role_required("advisor", "technician")
def print_quote(request, pk):
    return render(request, "advisor/quote_print.html", {"order": _get_order(pk)})


# ---------- Khách hàng xem phiếu ----------


@login_required
def customer_detail(request, pk):
    order = _get_order(pk)
    if order.vehicle.customer != get_customer(request.user):
        raise PermissionDenied
    return render(request, "customer/order_detail.html", {"order": order})


@login_required
@require_POST
def customer_decide(request, pk):
    """Khách đồng ý / từ chối báo giá trực tuyến."""
    order = _get_order(pk)
    if order.vehicle.customer != get_customer(request.user):
        raise PermissionDenied
    decision = S.APPROVED if request.POST.get("decision") == "approve" else S.CANCELLED
    if order.status != S.QUOTED:
        messages.error(request, "Phiếu không ở trạng thái chờ duyệt báo giá.")
    else:
        services.change_status(order, decision)
        messages.success(request, "Cảm ơn bạn! Garage đã nhận phản hồi báo giá.")
    return redirect("repairs:customer_detail", pk)
