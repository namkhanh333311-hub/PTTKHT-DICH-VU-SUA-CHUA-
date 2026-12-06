from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import StaffProfile, User


class RegisterForm(UserCreationForm):
    phone = forms.CharField(label="Số điện thoại", max_length=15)

    class Meta:
        model = User
        fields = ("username", "last_name", "first_name", "email", "phone")
        labels = {"last_name": "Họ", "first_name": "Tên"}

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if User.objects.filter(phone=phone).exists():
            raise forms.ValidationError("Số điện thoại đã được dùng cho một tài khoản khác.")
        return phone


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("last_name", "first_name", "email", "phone")
        labels = {"last_name": "Họ", "first_name": "Tên"}


class StaffCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "last_name", "first_name", "email", "phone", "role")
        labels = {"last_name": "Họ", "first_name": "Tên"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [c for c in User.Role.choices if c[0] != User.Role.CUSTOMER]


class StaffUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("last_name", "first_name", "email", "phone", "role", "is_active")
        labels = {"last_name": "Họ", "first_name": "Tên", "is_active": "Cho phép đăng nhập"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [c for c in User.Role.choices if c[0] != User.Role.CUSTOMER]


class StaffProfileForm(forms.ModelForm):
    class Meta:
        model = StaffProfile
        fields = ("position", "hired_date", "skills")
        widgets = {"hired_date": forms.DateInput(attrs={"type": "date"})}
