"""Nạp dữ liệu mẫu để demo: python manage.py seed_demo"""
import random
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import StaffProfile, User
from apps.appointments.models import Appointment
from apps.billing.models import Invoice, Payment
from apps.catalog.models import Service, ServiceCategory
from apps.customers.models import Customer, Vehicle
from apps.inventory.models import Part, StockReceipt, StockReceiptItem, Supplier
from apps.repairs import services as repair_services
from apps.repairs.models import ProgressUpdate, RepairOrder
from apps.warranty.models import Review, Warranty, WarrantyClaim

PASSWORD = "123456"

SERVICES = {
    "Bảo dưỡng định kỳ": [
        ("Thay dầu động cơ", "all", 80000, 30, 0),
        ("Bảo dưỡng cấp nhỏ (5.000 km)", "car", 350000, 90, 1),
        ("Bảo dưỡng cấp lớn (40.000 km)", "car", 1500000, 240, 3),
        ("Bảo dưỡng tổng quát xe máy", "motorbike", 150000, 60, 1),
    ],
    "Sửa chữa động cơ": [
        ("Vệ sinh kim phun, buồng đốt", "all", 450000, 90, 3),
        ("Thay dây curoa cam", "car", 800000, 180, 6),
        ("Đại tu động cơ", "car", 8000000, 1440, 12),
    ],
    "Phanh – gầm – lốp": [
        ("Thay má phanh", "all", 150000, 45, 3),
        ("Cân chỉnh thước lái", "car", 300000, 60, 0),
        ("Thay lốp / vá lốp", "all", 50000, 20, 0),
    ],
    "Điện – điều hòa": [
        ("Kiểm tra, nạp ga điều hòa", "car", 400000, 60, 3),
        ("Sửa hệ thống điện, đề", "all", 250000, 60, 3),
    ],
}

PARTS = [
    ("DAU-01", "Dầu nhớt Castrol 4L", "can", 650000, 520000, 0),
    ("DAU-02", "Dầu nhớt xe máy 1L", "chai", 120000, 90000, 0),
    ("LOC-01", "Lọc dầu ô tô", "cái", 150000, 100000, 3),
    ("LOC-02", "Lọc gió động cơ", "cái", 250000, 170000, 3),
    ("PHA-01", "Má phanh trước ô tô", "bộ", 900000, 650000, 6),
    ("PHA-02", "Má phanh xe máy", "bộ", 120000, 70000, 3),
    ("BUG-01", "Bugi NGK", "cái", 90000, 55000, 6),
    ("CUR-01", "Dây curoa cam", "sợi", 1200000, 850000, 12),
    ("ACQ-01", "Ắc quy GS 12V-45Ah", "bình", 1600000, 1250000, 12),
    ("LOP-01", "Lốp Michelin 205/55R16", "cái", 2100000, 1700000, 12),
    ("GAS-01", "Ga lạnh R134a", "bình", 300000, 180000, 0),
]

CUSTOMERS = [
    ("Nguyễn Văn An", "0901000001", [("51A-123.45", "car", "Toyota", "Vios", 2019)]),
    ("Trần Thị Bình", "0901000002", [("59X1-234.56", "motorbike", "Honda", "Air Blade", 2021)]),
    ("Lê Hoàng Cường", "0901000003", [("51G-678.90", "car", "Hyundai", "Accent", 2020),
                                       ("59C2-111.22", "motorbike", "Yamaha", "Exciter", 2018)]),
    ("Phạm Minh Dũng", "0901000004", [("30H-555.66", "car", "Mazda", "CX-5", 2022)]),
    ("Võ Thị Em", "0901000005", [("59P1-777.88", "motorbike", "Honda", "Vision", 2023)]),
    ("Đặng Quốc Phong", "0901000006", [("51K-246.80", "car", "Kia", "Morning", 2017)]),
]

COMPLAINTS = [
    "Bảo dưỡng định kỳ", "Xe kêu khi phanh", "Máy yếu, hao xăng", "Điều hòa không mát",
    "Đề khó nổ buổi sáng", "Thay dầu, kiểm tra tổng quát", "Lốp mòn, xe bị lệch lái",
]


class Command(BaseCommand):
    help = "Nạp dữ liệu mẫu (tài khoản demo, dịch vụ, phụ tùng, phiếu sửa chữa, hóa đơn...)"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Xóa dữ liệu nghiệp vụ cũ trước khi nạp")

    @transaction.atomic
    def handle(self, *args, reset=False, **options):
        if reset:
            for model in (Review, WarrantyClaim, Warranty, Payment, Invoice, RepairOrder, Appointment,
                          StockReceipt, Vehicle, Customer, Part, Supplier, Service, ServiceCategory):
                model.objects.all().delete()
            User.objects.exclude(is_superuser=True).delete()

        if RepairOrder.objects.exists():
            self.stdout.write(self.style.WARNING(
                "Đã có dữ liệu, bỏ qua. Dùng --reset để xóa và nạp lại."))
            return

        random.seed(42)
        now = timezone.now()

        # ---------- Tài khoản ----------
        def make_user(username, last, first, role, phone="", superuser=False):
            user, _ = User.objects.get_or_create(username=username, defaults={
                "last_name": last, "first_name": first, "role": role, "phone": phone,
                "is_staff": superuser, "is_superuser": superuser,
            })
            user.set_password(PASSWORD)
            user.save()
            return user

        make_user("admin", "Quản trị", "Hệ thống", User.Role.MANAGER, superuser=True)
        manager = make_user("quanly", "Nguyễn", "Quản Lý", User.Role.MANAGER, "0912000001")
        advisor = make_user("covan", "Trần", "Cố Vấn", User.Role.ADVISOR, "0912000002")
        tech1 = make_user("ktv1", "Lê", "Văn Thợ", User.Role.TECHNICIAN, "0912000003")
        tech2 = make_user("ktv2", "Phạm", "Hữu Máy", User.Role.TECHNICIAN, "0912000004")
        for u, pos in [(manager, "Quản lý garage"), (advisor, "Cố vấn dịch vụ"),
                       (tech1, "Kỹ thuật viên ô tô"), (tech2, "Kỹ thuật viên xe máy")]:
            StaffProfile.objects.get_or_create(user=u, defaults={"position": pos, "hired_date": now.date() - timedelta(days=700)})
        techs = [tech1, tech2]

        # ---------- Dịch vụ ----------
        services = []
        for cat_name, items in SERVICES.items():
            cat = ServiceCategory.objects.create(name=cat_name)
            for name, vtype, price, minutes, warranty in items:
                services.append(Service.objects.create(
                    category=cat, name=name, vehicle_type=vtype, price=price,
                    estimated_minutes=minutes, warranty_months=warranty,
                ))

        # ---------- Kho ----------
        sup1 = Supplier.objects.create(name="Công ty Phụ tùng Sài Gòn", phone="028 3800 1234", address="Q.10, TP.HCM")
        sup2 = Supplier.objects.create(name="Đại lý Dầu nhớt Phương Nam", phone="028 3900 5678", address="Q. Tân Bình, TP.HCM")
        parts = []
        receipt = StockReceipt.objects.create(supplier=sup1, created_by=manager, note="Nhập hàng đầu kỳ")
        for code, name, unit, sale, cost, warranty in PARTS:
            part = Part.objects.create(code=code, name=name, unit=unit, sale_price=sale,
                                       warranty_months=warranty, min_quantity=5)
            qty = random.choice([20, 30, 40])
            StockReceiptItem.objects.create(receipt=receipt, part=part, quantity=qty, unit_cost=cost)
            part.quantity = qty
            part.save()
            parts.append(part)
        StockReceipt.objects.filter(pk=receipt.pk).update(created_at=now - timedelta(days=200))
        r2 = StockReceipt.objects.create(supplier=sup2, created_by=manager, note="Bổ sung dầu nhớt")
        for part in parts[:2]:
            StockReceiptItem.objects.create(receipt=r2, part=part, quantity=10, unit_cost=PARTS[parts.index(part)][4])
            part.quantity += 10
            part.save()

        # ---------- Khách hàng & xe ----------
        vehicles = []
        for name, phone, vlist in CUSTOMERS:
            c = Customer.objects.create(full_name=name, phone=phone, email=f"{phone}@example.com", address="TP. Hồ Chí Minh")
            for plate, vtype, brand, model, year in vlist:
                vehicles.append(Vehicle.objects.create(customer=c, license_plate=plate, vehicle_type=vtype,
                                                       brand=brand, model=model, year=year))
        # tài khoản khách hàng demo gắn với khách đầu tiên
        khach = make_user("khach", "Nguyễn", "Văn An", User.Role.CUSTOMER, "0901000001")
        Customer.objects.filter(phone="0901000001").update(user=khach)

        # ---------- Phiếu sửa chữa đã hoàn tất trong 6 tháng qua ----------
        def build_order(vehicle, received_at, tech):
            order = RepairOrder.objects.create(
                vehicle=vehicle, advisor=advisor, technician=tech, odometer=random.randint(5, 80) * 1000,
                complaint=random.choice(COMPLAINTS), diagnosis="Đã kiểm tra, cần thực hiện các hạng mục trong báo giá.",
                expected_at=received_at + timedelta(hours=6),
            )
            fit = [s for s in services if s.vehicle_type in (vehicle.vehicle_type, "all")]
            for svc in random.sample(fit, k=random.randint(1, 2)):
                order.service_items.create(service=svc, price=svc.price)
            for part in random.sample(parts, k=random.randint(0, 2)):
                repair_services.add_part(order, part, 1)
            RepairOrder.objects.filter(pk=order.pk).update(received_at=received_at)
            order.refresh_from_db()
            return order

        reviews = ["Làm nhanh, giá hợp lý.", "Nhân viên tư vấn nhiệt tình.", "Xe chạy êm hơn hẳn.",
                   "Sẽ quay lại lần sau.", "Hơi lâu một chút nhưng làm kỹ."]
        for i in range(24):
            days_ago = random.randint(5, 180)
            received = now - timedelta(days=days_ago, hours=random.randint(0, 5))
            vehicle = random.choice(vehicles)
            order = build_order(vehicle, received, random.choice(techs))
            order.status = RepairOrder.Status.DELIVERED
            order.completed_at = received + timedelta(hours=5)
            order.delivered_at = received + timedelta(hours=7)
            order.save()
            ProgressUpdate.objects.create(order=order, author=order.technician, percent=100, note="Hoàn thành")
            invoice = Invoice.objects.create(order=order, subtotal=order.total, discount=0, vat_percent=0,
                                             created_by=advisor, status=Invoice.Status.PAID)
            pay = Payment.objects.create(invoice=invoice, amount=invoice.total, received_by=advisor,
                                         method=random.choice(["cash", "transfer", "card"]))
            Invoice.objects.filter(pk=invoice.pk).update(created_at=order.delivered_at)
            Payment.objects.filter(pk=pay.pk).update(paid_at=order.delivered_at)
            start = order.delivered_at.date()
            for item in order.service_items.all():
                if item.service.warranty_months:
                    Warranty.objects.create(order=order, item_description=item.service.name, start_date=start,
                                            end_date=start + timedelta(days=30 * item.service.warranty_months))
            for item in order.part_items.all():
                if item.part.warranty_months:
                    Warranty.objects.create(order=order, item_description=item.part.name, start_date=start,
                                            end_date=start + timedelta(days=30 * item.part.warranty_months))
            if random.random() < 0.6:
                Review.objects.create(order=order, rating=random.choice([4, 5, 5, 5, 3]), comment=random.choice(reviews))

        # một yêu cầu bảo hành đang chờ
        w = Warranty.objects.filter(order__vehicle__customer__phone="0901000001", end_date__gte=now.date()).first() \
            or Warranty.objects.filter(end_date__gte=now.date()).first()
        if w:
            WarrantyClaim.objects.create(warranty=w, description="Sau khi sửa khoảng 1 tháng thấy có tiếng kêu lại.")

        # ---------- Phiếu đang xử lý (đủ các trạng thái để demo) ----------
        S = RepairOrder.Status
        car_an = Vehicle.objects.get(license_plate="51A-123.45")
        o1 = build_order(car_an, now - timedelta(hours=3), tech1)  # chờ khách duyệt báo giá
        o1.status = S.QUOTED
        o1.save()
        o2 = build_order(vehicles[3], now - timedelta(hours=5), tech1)  # đang sửa
        o2.status = S.IN_PROGRESS
        o2.save()
        ProgressUpdate.objects.create(order=o2, author=tech1, percent=40, note="Đã tháo kiểm tra, đang thay phụ tùng")
        o3 = build_order(vehicles[1], now - timedelta(hours=8), tech2)  # sửa xong, chờ lập hóa đơn
        o3.status = S.DONE
        o3.completed_at = now - timedelta(hours=1)
        o3.save()
        ProgressUpdate.objects.create(order=o3, author=tech2, percent=100, note="Đã xong, chạy thử ổn định")
        o4 = RepairOrder.objects.create(vehicle=vehicles[5], advisor=advisor, odometer=65000,
                                        complaint="Đèn báo check engine sáng")  # vừa tiếp nhận
        o5 = build_order(vehicles[2], now - timedelta(days=1), tech2)  # đã có hóa đơn, khách mới trả một phần
        o5.status = S.DONE
        o5.completed_at = now - timedelta(hours=20)
        o5.save()
        inv = Invoice.objects.create(order=o5, subtotal=o5.total, discount=0, vat_percent=0, created_by=advisor)
        Payment.objects.create(invoice=inv, amount=(inv.total / 2).quantize(Decimal("1")), received_by=advisor)
        inv.refresh_status()

        # ---------- Lịch hẹn ----------
        tomorrow = timezone.localtime(now).replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=1)
        a1 = Appointment.objects.create(customer=car_an.customer, vehicle=car_an, scheduled_at=tomorrow,
                                        description="Bảo dưỡng 40.000 km")
        a1.services.set([s for s in services if "cấp lớn" in s.name])
        a2 = Appointment.objects.create(customer=vehicles[4].customer, vehicle=vehicles[4],
                                        scheduled_at=tomorrow + timedelta(hours=2), description="Xe đề không nổ",
                                        status=Appointment.Status.CONFIRMED)
        a2.services.set([s for s in services if "điện" in s.name.lower()])
        today_slot = timezone.localtime(now).replace(hour=15, minute=0, second=0, microsecond=0)
        if today_slot > now:
            Appointment.objects.create(customer=vehicles[5].customer, vehicle=vehicles[5], scheduled_at=today_slot,
                                       description="Kiểm tra phanh", status=Appointment.Status.CONFIRMED)

        self.stdout.write(self.style.SUCCESS(
            f"Đã nạp dữ liệu mẫu. Mật khẩu tất cả tài khoản: {PASSWORD}\n"
            "  admin  (quản trị hệ thống, vào được /admin/)\n"
            "  quanly (quản lý)   covan (cố vấn dịch vụ)\n"
            "  ktv1, ktv2 (kỹ thuật viên)   khach (khách hàng)"
        ))
