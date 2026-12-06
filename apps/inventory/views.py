from django.shortcuts import render

from apps.accounts.decorators import role_required

from .models import Part


@role_required("manager")
def stock(request):
    parts = Part.objects.all()
    return render(request, "manager/stock.html", {"parts": parts})
