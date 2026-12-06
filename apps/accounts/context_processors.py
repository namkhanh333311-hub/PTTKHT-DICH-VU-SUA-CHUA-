from django.conf import settings


def garage(request):
    user = request.user
    role = None
    if user.is_authenticated:
        role = "manager" if user.is_superuser else user.role
    return {
        "GARAGE_NAME": settings.GARAGE_NAME,
        "GARAGE_ADDRESS": settings.GARAGE_ADDRESS,
        "GARAGE_PHONE": settings.GARAGE_PHONE,
        "role": role,
        "is_staff_role": role in ("advisor", "technician", "manager"),
    }
