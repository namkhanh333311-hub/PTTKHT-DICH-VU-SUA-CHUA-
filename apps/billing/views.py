from django.shortcuts import render

from apps.accounts.decorators import role_required

from .models import Invoice


@role_required("advisor")
def invoice_list(request):
    invoices = Invoice.objects.select_related("order__vehicle")
    return render(request, "advisor/invoices.html", {"invoices": invoices})
