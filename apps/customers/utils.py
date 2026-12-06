from django.http import Http404


def get_customer(user):
    """Hồ sơ khách hàng của tài khoản đang đăng nhập."""
    customer = getattr(user, "customer", None)
    if customer is None:
        raise Http404("Tài khoản này chưa có hồ sơ khách hàng.")
    return customer
