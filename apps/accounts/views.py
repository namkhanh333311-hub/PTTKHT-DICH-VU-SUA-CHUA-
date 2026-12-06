from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.customers.models import Customer

from .forms import RegisterForm

ROLE_HOME = {
    "customer": "customers:my_vehicles",
    "advisor": "appointments:list",
    "technician": "repairs:my_tasks",
    "manager": "reports:dashboard",
}


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        Customer.objects.get_or_create(
            phone=user.phone or f"u{user.pk}",
            defaults={"user": user, "full_name": user.get_full_name() or user.username, "email": user.email},
        )
        login(request, user)
        return redirect("accounts:dashboard")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request):
    """Chuyển hướng tới trang chính theo vai trò."""
    role = "manager" if request.user.is_superuser else request.user.role
    return redirect(ROLE_HOME.get(role, "public:home"))
