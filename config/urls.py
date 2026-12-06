from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.catalog.urls")),  # trang chủ, bảng giá (public)
    path("tai-khoan/", include("apps.accounts.urls")),
    path("khach-hang/", include("apps.customers.urls")),
    path("kho/", include("apps.inventory.urls")),
    path("lich-hen/", include("apps.appointments.urls")),
    path("sua-chua/", include("apps.repairs.urls")),
    path("hoa-don/", include("apps.billing.urls")),
    path("bao-hanh/", include("apps.warranty.urls")),
    path("bao-cao/", include("apps.reports.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
