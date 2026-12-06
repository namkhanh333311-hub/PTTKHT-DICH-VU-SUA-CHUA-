from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.decorators import role_required
from apps.repairs.models import RepairOrder

from .forms import InvoiceForm, PaymentForm
from .models import Invoice


def _can_view(user, invoice):
    if user.is_superuser or user.role in ("advisor", "manager"):
        return True
    customer = getattr(user, "customer", None)
    return customer is not None and invoice.order.vehicle.customer_id == customer.pk


@role_required("advisor")
def invoice_list(request):
    invoices = Invoice.objects.select_related("order__vehicle__customer").prefetch_related("payments")
    status = request.GET.get("status", "")
    q = request.GET.get("q", "").strip()
    if status:
        invoices = invoices.filter(status=status)
    if q:
        invoices = invoices.filter(
            Q(order__vehicle__license_plate__icontains=q) | Q(order__vehicle__customer__full_name__icontains=q)
        )
    waiting = RepairOrder.objects.filter(status=RepairOrder.Status.DONE, invoice__isnull=True).select_related("vehicle")
    return render(request, "advisor/invoices.html", {
        "invoices": invoices, "waiting": waiting, "status": status, "q": q, "statuses": Invoice.Status.choices,
    })


@role_required("advisor")
def invoice_create(request, order_pk):
    order = get_object_or_404(RepairOrder, pk=order_pk)
    if hasattr(order, "invoice"):
        return redirect("billing:detail", order.invoice.pk)
    if order.status != RepairOrder.Status.DONE:
        messages.error(request, "Chỉ lập hóa đơn khi xe đã sửa xong.")
        return redirect("repairs:detail", order.pk)
    subtotal = order.total
    form = InvoiceForm(request.POST or None, subtotal=subtotal)
    if request.method == "POST" and form.is_valid():
        invoice = form.save(commit=False)
        invoice.order = order
        invoice.subtotal = subtotal
        invoice.created_by = request.user
        invoice.save()
        messages.success(request, f"Đã lập hóa đơn {invoice.code}.")
        return redirect("billing:detail", invoice.pk)
    return render(request, "advisor/invoice_create.html", {"order": order, "form": form, "subtotal": subtotal})


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related("order__vehicle__customer"), pk=pk)
    if not _can_view(request.user, invoice):
        raise PermissionDenied
    is_staff = request.user.is_superuser or request.user.role in ("advisor", "manager")
    form = PaymentForm(remaining=invoice.remaining) if is_staff else None
    return render(request, "advisor/invoice_detail.html", {"invoice": invoice, "form": form, "is_staff": is_staff})


@role_required("advisor")
@require_POST
def add_payment(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    form = PaymentForm(request.POST, remaining=invoice.remaining)
    if form.is_valid():
        payment = form.save(commit=False)
        payment.invoice = invoice
        payment.received_by = request.user
        payment.save()
        invoice.refresh_status()
        messages.success(request, f"Đã thu {payment.amount:,.0f} đ.")
    else:
        for errors in form.errors.values():
            messages.error(request, errors[0])
    return redirect("billing:detail", pk)


@login_required
def invoice_print(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related("order__vehicle__customer"), pk=pk)
    if not _can_view(request.user, invoice):
        raise PermissionDenied
    return render(request, "advisor/invoice_print.html", {"invoice": invoice})
