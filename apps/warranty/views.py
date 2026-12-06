from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Warranty


@login_required
def my_warranties(request):
    items = Warranty.objects.filter(order__vehicle__customer__user=request.user)
    return render(request, "customer/warranties.html", {"warranties": items})
