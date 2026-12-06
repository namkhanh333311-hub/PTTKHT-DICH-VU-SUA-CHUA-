"""Kiểm thử quy trình nghiệp vụ chính: python manage.py test"""
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.appointments.models import Appointment
from apps.billing.models import Invoice
from apps.catalog.models import Service, ServiceCategory
from apps.customers.models import Customer, Vehicle
from apps.inventory.models import Part
from apps.repairs.models import RepairOrder
from apps.warranty.models import Review, Warranty

S = RepairOrder.Status


class WorkflowTest(TestCase):
    def setUp(self):
        self.advisor = User.objects.create_user("covan", password="x", role=User.Role.ADVISOR)
        self.tech = User.objects.create_user("ktv", password="x", role=User.Role.TECHNICIAN)
        self.manager = User.objects.create_user("ql", password="x", role=User.Role.MANAGER)
        self.cust_user = User.objects.create_user("khach", password="x", role=User.Role.CUSTOMER, phone="0900")
        self.customer = Customer.objects.create(user=self.cust_user, full_name="Khách A", phone="0900")
        self.vehicle = Vehicle.objects.create(customer=self.customer, license_plate="51A-111.11",
                                              vehicle_type="car", brand="Toyota")
        cat = ServiceCategory.objects.create(name="Bảo dưỡng")
        self.service = Service.objects.create(category=cat, name="Thay má phanh", price=150000, warranty_months=3)
        self.part = Part.objects.create(code="P1", name="Má phanh", sale_price=500000, quantity=10, warranty_months=6)

    def login(self, user):
        self.client.force_login(user)

    def test_full_repair_flow(self):
        # 1. Khách vãng lai đặt lịch
        when = (timezone.localtime() + timedelta(days=1)).replace(hour=9, minute=0)
        r = self.client.post(reverse("appointments:book"), {
            "full_name": "Khách B", "phone": "0911", "license_plate": "59x1-222.22", "vehicle_type": "motorbike",
            "brand": "Honda", "scheduled_at": when.strftime("%Y-%m-%dT%H:%M"), "services": [self.service.pk],
        })
        self.assertEqual(r.status_code, 302)
        appt = Appointment.objects.get()
        self.assertEqual(appt.vehicle.license_plate, "59X1-222.22")

        # 2. Cố vấn tiếp nhận xe theo lịch hẹn
        self.login(self.advisor)
        r = self.client.post(reverse("repairs:create") + f"?lich_hen={appt.pk}", {
            "vehicle": appt.vehicle.pk, "odometer": 1000, "complaint": "Phanh kêu", "technician": self.tech.pk,
        })
        order = RepairOrder.objects.get()
        self.assertRedirects(r, reverse("repairs:detail", args=[order.pk]))
        appt.refresh_from_db()
        self.assertEqual(appt.status, Appointment.Status.ARRIVED)
        self.assertEqual(order.service_items.count(), 1)  # dịch vụ từ lịch hẹn

        # 3. Thêm phụ tùng -> trừ kho
        self.client.post(reverse("repairs:add_part", args=[order.pk]), {"part": self.part.pk, "quantity": 2})
        self.part.refresh_from_db()
        self.assertEqual(self.part.quantity, 8)
        self.assertEqual(order.total, 150000 + 2 * 500000)

        # 4. Gửi báo giá
        self.client.post(reverse("repairs:change_status", args=[order.pk, S.QUOTED]))
        order.refresh_from_db()
        self.assertEqual(order.status, S.QUOTED)

        # 5. Khách (chủ xe) duyệt báo giá online
        owner = User.objects.create_user("khachb", password="x", role=User.Role.CUSTOMER)
        order.vehicle.customer.user = owner
        order.vehicle.customer.save()
        # khách khác không được duyệt hộ
        self.login(self.cust_user)
        r = self.client.post(reverse("repairs:customer_decide", args=[order.pk]), {"decision": "approve"})
        self.assertEqual(r.status_code, 403)
        self.login(owner)
        self.client.post(reverse("repairs:customer_decide", args=[order.pk]), {"decision": "approve"})
        order.refresh_from_db()
        self.assertEqual(order.status, S.APPROVED)

        # 6. KTV cập nhật tiến độ -> tự chuyển "đang sửa", rồi hoàn thành
        self.login(self.tech)
        self.client.post(reverse("repairs:add_progress", args=[order.pk]), {"percent": 50, "note": "Đang thay"})
        order.refresh_from_db()
        self.assertEqual(order.status, S.IN_PROGRESS)
        self.client.post(reverse("repairs:change_status", args=[order.pk, S.DONE]))
        order.refresh_from_db()
        self.assertEqual(order.status, S.DONE)
        self.assertIsNotNone(order.completed_at)

        # 7. Chưa thanh toán thì không giao xe được
        self.login(self.advisor)
        self.client.post(reverse("repairs:change_status", args=[order.pk, S.DELIVERED]))
        order.refresh_from_db()
        self.assertEqual(order.status, S.DONE)

        # 8. Lập hóa đơn (giảm 50.000, VAT 10%) và thu tiền 2 lần
        self.client.post(reverse("billing:create", args=[order.pk]), {"discount": 50000, "vat_percent": 10})
        invoice = Invoice.objects.get()
        self.assertEqual(invoice.total, (1150000 - 50000) * 110 / 100)
        self.client.post(reverse("billing:add_payment", args=[invoice.pk]), {"amount": 500000, "method": "cash"})
        invoice.refresh_from_db()
        self.assertEqual(invoice.status, Invoice.Status.PARTIAL)
        # thu vượt số còn lại bị từ chối
        self.client.post(reverse("billing:add_payment", args=[invoice.pk]), {"amount": 99999999, "method": "cash"})
        self.assertEqual(invoice.payments.count(), 1)
        self.client.post(reverse("billing:add_payment", args=[invoice.pk]), {"amount": invoice.remaining, "method": "transfer"})
        invoice.refresh_from_db()
        self.assertEqual(invoice.status, Invoice.Status.PAID)

        # 9. Giao xe -> tạo bảo hành cho dịch vụ & phụ tùng
        self.client.post(reverse("repairs:change_status", args=[order.pk, S.DELIVERED]))
        order.refresh_from_db()
        self.assertEqual(order.status, S.DELIVERED)
        self.assertEqual(Warranty.objects.filter(order=order).count(), 2)

        # 10. Khách đánh giá
        self.login(owner)
        self.client.post(reverse("warranty:review_create", args=[order.pk]), {"rating": 5, "comment": "Tốt"})
        self.assertTrue(Review.objects.filter(order=order, rating=5).exists())

    def test_cannot_use_more_parts_than_stock(self):
        order = RepairOrder.objects.create(vehicle=self.vehicle, advisor=self.advisor, complaint="x")
        self.login(self.advisor)
        self.client.post(reverse("repairs:add_part", args=[order.pk]), {"part": self.part.pk, "quantity": 99})
        self.assertEqual(order.part_items.count(), 0)
        self.part.refresh_from_db()
        self.assertEqual(self.part.quantity, 10)

    def test_cancel_returns_parts_to_stock(self):
        order = RepairOrder.objects.create(vehicle=self.vehicle, advisor=self.advisor, complaint="x")
        self.login(self.advisor)
        self.client.post(reverse("repairs:add_part", args=[order.pk]), {"part": self.part.pk, "quantity": 3})
        self.client.post(reverse("repairs:change_status", args=[order.pk, S.CANCELLED]))
        self.part.refresh_from_db()
        self.assertEqual(self.part.quantity, 10)

    def test_quote_requires_items(self):
        order = RepairOrder.objects.create(vehicle=self.vehicle, advisor=self.advisor, complaint="x")
        self.login(self.advisor)
        self.client.post(reverse("repairs:change_status", args=[order.pk, S.QUOTED]))
        order.refresh_from_db()
        self.assertEqual(order.status, S.RECEIVED)

    def test_stock_receipt_increases_quantity(self):
        from apps.inventory.models import Supplier
        sup = Supplier.objects.create(name="NCC")
        self.login(self.manager)
        data = {"supplier": sup.pk, "note": "", "items-TOTAL_FORMS": 1, "items-INITIAL_FORMS": 0,
                "items-MIN_NUM_FORMS": 1, "items-MAX_NUM_FORMS": 1000,
                "items-0-part": self.part.pk, "items-0-quantity": 5, "items-0-unit_cost": 300000}
        self.client.post(reverse("inventory:receipt_create"), data)
        self.part.refresh_from_db()
        self.assertEqual(self.part.quantity, 15)

    def test_role_permissions(self):
        self.login(self.cust_user)
        self.assertEqual(self.client.get(reverse("reports:dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("repairs:list")).status_code, 403)
        self.login(self.tech)
        self.assertEqual(self.client.get(reverse("billing:list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("repairs:my_tasks")).status_code, 200)
        self.login(self.manager)
        for name in ("reports:dashboard", "reports:statistics", "inventory:stock", "repairs:list"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_register_links_existing_customer(self):
        walk_in = Customer.objects.create(full_name="Khách cũ", phone="0988")
        self.client.post(reverse("accounts:register"), {
            "username": "moi", "last_name": "Khách", "first_name": "Cũ", "email": "", "phone": "0988",
            "password1": "MatKhau@2024", "password2": "MatKhau@2024",
        })
        walk_in.refresh_from_db()
        self.assertEqual(walk_in.user.username, "moi")
