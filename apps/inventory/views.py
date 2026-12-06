from django.contrib import messages
from django.db import transaction
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.decorators import role_required

from .forms import PartForm, ReceiptItemFormSet, StockReceiptForm, SupplierForm
from .models import Part, StockReceipt, Supplier


@role_required("manager")
def stock(request):
    q = request.GET.get("q", "").strip()
    low = request.GET.get("sap_het") == "1"
    parts = Part.objects.all()
    if q:
        parts = parts.filter(Q(code__icontains=q) | Q(name__icontains=q))
    if low:
        parts = parts.filter(quantity__lte=F("min_quantity"))
    return render(request, "manager/stock.html", {"parts": parts, "q": q, "low": low})


@role_required("manager")
def part_create(request):
    form = PartForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã thêm phụ tùng. Tồn kho tăng khi lập phiếu nhập.")
        return redirect("inventory:stock")
    return render(request, "manager/form.html", {"title": "Thêm phụ tùng", "forms": [form], "back": "inventory:stock"})


@role_required("manager")
def part_edit(request, pk):
    part = get_object_or_404(Part, pk=pk)
    form = PartForm(request.POST or None, instance=part)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã cập nhật phụ tùng.")
        return redirect("inventory:stock")
    return render(request, "manager/form.html", {"title": f"Sửa phụ tùng: {part.name}", "forms": [form], "back": "inventory:stock"})


@role_required("manager")
def supplier_list(request):
    form = SupplierForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã thêm nhà cung cấp.")
        return redirect("inventory:suppliers")
    return render(request, "manager/suppliers.html", {"suppliers": Supplier.objects.all(), "form": form})


@role_required("manager")
def receipt_list(request):
    receipts = StockReceipt.objects.select_related("supplier", "created_by").prefetch_related("items")
    return render(request, "manager/receipts.html", {"receipts": receipts})


@role_required("manager")
def receipt_create(request):
    form = StockReceiptForm(request.POST or None)
    formset = ReceiptItemFormSet(request.POST or None)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        with transaction.atomic():
            receipt = form.save(commit=False)
            receipt.created_by = request.user
            receipt.save()
            formset.instance = receipt
            for item in formset.save():
                Part.objects.filter(pk=item.part_id).update(quantity=F("quantity") + item.quantity)
        messages.success(request, f"Đã lập phiếu nhập {receipt}, tồn kho đã được cập nhật.")
        return redirect("inventory:receipt_detail", receipt.pk)
    return render(request, "manager/receipt_form.html", {"form": form, "formset": formset})


@role_required("manager")
def receipt_detail(request, pk):
    receipt = get_object_or_404(StockReceipt.objects.select_related("supplier", "created_by"), pk=pk)
    return render(request, "manager/receipt_detail.html", {"receipt": receipt})
