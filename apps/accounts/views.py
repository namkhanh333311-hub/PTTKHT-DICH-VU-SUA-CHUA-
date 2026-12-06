from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import get_object_or_404, redirect, render

from apps.customers.models import Customer

from .decorators import role_required
from .forms import ProfileForm, RegisterForm, StaffCreateForm, StaffProfileForm, StaffUserForm
from .models import StaffProfile, User

ROLE_HOME = {
    "customer": "customers:my_vehicles",
    "advisor": "repairs:list",
    "technician": "repairs:my_tasks",
    "manager": "reports:dashboard",
}


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        full_name = f"{user.last_name} {user.first_name}".strip() or user.username
        # Nếu khách đã từng sửa xe tại garage (có hồ sơ theo SĐT) thì gắn tài khoản vào hồ sơ đó.
        customer = Customer.objects.filter(phone=user.phone, user__isnull=True).first()
        if customer:
            customer.user = user
            customer.save(update_fields=["user"])
        else:
            Customer.objects.create(user=user, full_name=full_name, phone=user.phone, email=user.email)
        login(request, user)
        messages.success(request, "Đăng ký thành công. Chào mừng bạn!")
        return redirect("accounts:dashboard")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request):
    """Chuyển hướng tới trang chính theo vai trò."""
    role = "manager" if request.user.is_superuser else request.user.role
    return redirect(ROLE_HOME.get(role, "public:home"))


@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user, prefix="p")
    pw_form = PasswordChangeForm(request.user, request.POST or None, prefix="pw")
    if request.method == "POST":
        if "save_profile" in request.POST and form.is_valid():
            form.save()
            customer = getattr(request.user, "customer", None)
            if customer:
                customer.email = request.user.email
                customer.save(update_fields=["email"])
            messages.success(request, "Đã cập nhật thông tin.")
            return redirect("accounts:profile")
        if "change_password" in request.POST and pw_form.is_valid():
            user = pw_form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Đã đổi mật khẩu.")
            return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"form": form, "pw_form": pw_form})


@role_required("manager")
def staff_list(request):
    staff = User.objects.exclude(role=User.Role.CUSTOMER).select_related("staff_profile").order_by("role", "username")
    return render(request, "manager/staff_list.html", {"staff": staff})


@role_required("manager")
def staff_create(request):
    form = StaffCreateForm(request.POST or None)
    profile_form = StaffProfileForm(request.POST or None)
    if request.method == "POST" and form.is_valid() and profile_form.is_valid():
        user = form.save()
        profile = profile_form.save(commit=False)
        profile.user = user
        profile.save()
        messages.success(request, f"Đã tạo tài khoản nhân viên {user.username}.")
        return redirect("accounts:staff_list")
    return render(request, "manager/form.html", {
        "title": "Thêm nhân viên", "forms": [form, profile_form], "back": "accounts:staff_list",
    })


@role_required("manager")
def staff_edit(request, pk):
    user = get_object_or_404(User.objects.exclude(role=User.Role.CUSTOMER), pk=pk)
    profile, _ = StaffProfile.objects.get_or_create(user=user)
    form = StaffUserForm(request.POST or None, instance=user)
    profile_form = StaffProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid() and profile_form.is_valid():
        form.save()
        profile_form.save()
        messages.success(request, "Đã cập nhật nhân viên.")
        return redirect("accounts:staff_list")
    return render(request, "manager/form.html", {
        "title": f"Sửa nhân viên: {user.username}", "forms": [form, profile_form], "back": "accounts:staff_list",
    })
