from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.decorators import role_required
from apps.customers.utils import get_customer
from apps.repairs.models import RepairOrder

from .forms import ClaimForm, ClaimResponseForm, ReviewForm
from .models import Review, Warranty, WarrantyClaim


@login_required
def my_warranties(request):
    customer = get_customer(request.user)
    items = Warranty.objects.filter(order__vehicle__customer=customer).select_related(
        "order__vehicle").prefetch_related("claims")
    return render(request, "customer/warranties.html", {"warranties": items, "form": ClaimForm()})


@login_required
@require_POST
def claim_create(request, pk):
    warranty = get_object_or_404(Warranty, pk=pk, order__vehicle__customer=get_customer(request.user))
    form = ClaimForm(request.POST)
    if not warranty.is_valid:
        messages.error(request, "Bảo hành đã hết hạn.")
    elif form.is_valid():
        claim = form.save(commit=False)
        claim.warranty = warranty
        claim.save()
        messages.success(request, "Đã gửi yêu cầu bảo hành. Garage sẽ liên hệ bạn.")
    return redirect("warranty:mine")


@login_required
def review_create(request, order_pk):
    order = get_object_or_404(
        RepairOrder, pk=order_pk, vehicle__customer=get_customer(request.user), status=RepairOrder.Status.DELIVERED
    )
    if hasattr(order, "review"):
        messages.info(request, "Bạn đã đánh giá phiếu này.")
        return redirect("customers:history")
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        review = form.save(commit=False)
        review.order = order
        review.save()
        messages.success(request, "Cảm ơn bạn đã đánh giá!")
        return redirect("customers:history")
    return render(request, "customer/review_form.html", {"form": form, "order": order})


@role_required("advisor")
def claim_list(request):
    claims = WarrantyClaim.objects.select_related("warranty__order__vehicle__customer")
    return render(request, "advisor/claims.html", {"claims": claims})


@role_required("advisor")
def claim_respond(request, pk):
    claim = get_object_or_404(WarrantyClaim.objects.select_related("warranty__order__vehicle__customer"), pk=pk)
    form = ClaimResponseForm(request.POST or None, instance=claim)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã cập nhật yêu cầu bảo hành.")
        return redirect("warranty:claims")
    return render(request, "advisor/claim_respond.html", {"claim": claim, "form": form})


@role_required("manager")
def review_list(request):
    reviews = Review.objects.select_related("order__vehicle__customer", "order__technician").order_by("-created_at")
    return render(request, "manager/reviews.html", {
        "reviews": reviews, "avg": reviews.aggregate(a=Avg("rating"))["a"],
    })
