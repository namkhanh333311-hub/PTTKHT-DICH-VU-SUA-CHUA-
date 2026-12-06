# Phân tích thiết kế hệ thống – Website quản lý dịch vụ sửa chữa xe

Tài liệu tóm tắt dùng cho báo cáo môn PTTKHT. Các sơ đồ viết bằng Mermaid (xem trực tiếp trên GitHub,
hoặc dán vào https://mermaid.live để xuất ảnh đưa vào báo cáo Word).

## 1. Tác nhân (Actor)

| Tác nhân | Mô tả |
|---|---|
| Khách vãng lai | Xem bảng giá, đặt lịch không cần tài khoản, đăng ký tài khoản |
| Khách hàng | Quản lý xe, đặt/hủy lịch, duyệt báo giá online, theo dõi tiến độ, xem hóa đơn, bảo hành, đánh giá |
| Cố vấn dịch vụ | Xác nhận lịch hẹn, tiếp nhận xe, lập báo giá, phân công KTV, lập hóa đơn, thu tiền, giao xe, xử lý bảo hành |
| Kỹ thuật viên | Xem việc được giao, cập nhật chẩn đoán & tiến độ, đánh dấu hoàn thành |
| Quản lý | Toàn bộ quyền cố vấn + dashboard, thống kê, kho, nhập kho, dịch vụ & giá, nhân viên, đánh giá |

## 2. Danh sách chức năng (Use case)

```mermaid
flowchart LR
  KV([Khách vãng lai]) --- UC1[Xem bảng giá] & UC2[Đặt lịch] & UC3[Đăng ký]
  KH([Khách hàng]) --- UC2 & UC4[Quản lý xe] & UC5[Duyệt báo giá] & UC6[Theo dõi tiến độ] & UC7[Xem hóa đơn] & UC8[Yêu cầu bảo hành] & UC9[Đánh giá]
  CV([Cố vấn dịch vụ]) --- UC10[Xác nhận lịch hẹn] & UC11[Tiếp nhận xe] & UC12[Lập báo giá] & UC13[Phân công KTV] & UC14[Lập hóa đơn & thu tiền] & UC15[Giao xe] & UC16[Xử lý bảo hành] & UC17[Quản lý khách hàng]
  KTV([Kỹ thuật viên]) --- UC18[Xem việc được giao] & UC19[Cập nhật tiến độ]
  QL([Quản lý]) --- UC20[Dashboard & thống kê] & UC21[Quản lý kho / nhập kho] & UC22[Quản lý dịch vụ & giá] & UC23[Quản lý nhân viên]
```

## 3. Quy trình sửa chữa (trạng thái phiếu sửa chữa)

```mermaid
stateDiagram-v2
  [*] --> DaTiepNhan: Cố vấn tiếp nhận xe
  DaTiepNhan --> DaBaoGia: Thêm dịch vụ/phụ tùng, gửi báo giá
  DaTiepNhan --> DaHuy
  DaBaoGia --> KhachDongY: Khách duyệt online / tại quầy
  DaBaoGia --> DaHuy: Khách từ chối
  KhachDongY --> DangSua: KTV bắt đầu / cập nhật tiến độ
  KhachDongY --> DaHuy
  DangSua --> HoanThanh: KTV báo hoàn thành
  HoanThanh --> DaGiaoXe: Hóa đơn đã thanh toán đủ → tạo phiếu bảo hành
  DaGiaoXe --> [*]
  DaHuy --> [*]: Hoàn phụ tùng về kho
```

Quy tắc nghiệp vụ chính (cài đặt trong `apps/repairs/services.py`):

- Chỉ gửi báo giá khi phiếu có ít nhất 1 hạng mục.
- Thêm phụ tùng vào phiếu → trừ tồn kho ngay; không đủ hàng thì báo lỗi. Xóa phụ tùng / hủy phiếu → hoàn kho.
- Bắt đầu sửa phải có kỹ thuật viên được phân công.
- Chỉ lập hóa đơn khi phiếu ở trạng thái *Hoàn thành*; sau khi lập hóa đơn thì khóa hạng mục.
- Chỉ giao xe khi hóa đơn đã thanh toán đủ; khi giao xe hệ thống tự tạo phiếu bảo hành theo số tháng bảo hành của từng dịch vụ/phụ tùng.
- Hóa đơn: Tổng = (Tạm tính − Giảm giá) × (1 + VAT%). Cho phép thanh toán nhiều lần; trạng thái tự chuyển *Chưa thanh toán → Một phần → Đã thanh toán*.
- Nhập kho bằng phiếu nhập (nhiều dòng) → cộng tồn kho. Phụ tùng có tồn ≤ mức tối thiểu được cảnh báo.

## 4. Sơ đồ thực thể – liên kết (ERD)

```mermaid
erDiagram
  USER ||--o| STAFF_PROFILE : "có"
  USER ||--o| CUSTOMER : "tài khoản của"
  CUSTOMER ||--o{ VEHICLE : "sở hữu"
  CUSTOMER ||--o{ APPOINTMENT : "đặt"
  VEHICLE ||--o{ APPOINTMENT : ""
  APPOINTMENT }o--o{ SERVICE : "quan tâm"
  SERVICE_CATEGORY ||--o{ SERVICE : "gồm"
  VEHICLE ||--o{ REPAIR_ORDER : "được sửa"
  APPOINTMENT |o--o| REPAIR_ORDER : "tạo ra"
  USER ||--o{ REPAIR_ORDER : "cố vấn / KTV"
  REPAIR_ORDER ||--o{ REPAIR_SERVICE_ITEM : ""
  REPAIR_ORDER ||--o{ REPAIR_PART_ITEM : ""
  REPAIR_ORDER ||--o{ PROGRESS_UPDATE : ""
  REPAIR_ORDER ||--o{ VEHICLE_PHOTO : ""
  SERVICE ||--o{ REPAIR_SERVICE_ITEM : ""
  PART ||--o{ REPAIR_PART_ITEM : ""
  SUPPLIER ||--o{ STOCK_RECEIPT : "cung cấp"
  STOCK_RECEIPT ||--o{ STOCK_RECEIPT_ITEM : ""
  PART ||--o{ STOCK_RECEIPT_ITEM : ""
  REPAIR_ORDER ||--o| INVOICE : "thanh toán bằng"
  INVOICE ||--o{ PAYMENT : ""
  REPAIR_ORDER ||--o{ WARRANTY : "được bảo hành"
  WARRANTY ||--o{ WARRANTY_CLAIM : ""
  REPAIR_ORDER ||--o| REVIEW : "được đánh giá"
```

## 5. Bảng dữ liệu chính

| Bảng (model) | App | Trường chính |
|---|---|---|
| User | accounts | username, họ, tên, email, phone, **role** (customer/advisor/technician/manager) |
| StaffProfile | accounts | user, chức vụ, ngày vào làm, chuyên môn |
| Customer | customers | họ tên, SĐT (duy nhất), email, địa chỉ, user (nếu có tài khoản) |
| Vehicle | customers | biển số (duy nhất), loại (ô tô/xe máy), hãng, dòng, năm, màu, số khung |
| ServiceCategory, Service | catalog | tên, mô tả, áp dụng cho loại xe, giá công, thời gian dự kiến, số tháng bảo hành |
| Part | inventory | mã, tên, đơn vị, giá bán, tồn kho, tồn tối thiểu, bảo hành |
| Supplier, StockReceipt, StockReceiptItem | inventory | phiếu nhập: NCC, người lập, dòng (phụ tùng, SL, giá nhập) |
| Appointment | appointments | khách, xe, thời gian hẹn, dịch vụ quan tâm, mô tả, trạng thái |
| RepairOrder | repairs | xe, lịch hẹn, cố vấn, KTV, số km, yêu cầu, chẩn đoán, trạng thái, các mốc thời gian |
| RepairServiceItem / RepairPartItem | repairs | phiếu, dịch vụ/phụ tùng, đơn giá (chốt tại thời điểm báo giá), số lượng |
| ProgressUpdate, VehiclePhoto | repairs | tiến độ (%), ghi chú, người cập nhật; ảnh hiện trạng xe |
| Invoice, Payment | billing | tạm tính, giảm giá, VAT, trạng thái; các lần thanh toán (số tiền, hình thức) |
| Warranty, WarrantyClaim, Review | warranty | hạng mục, ngày bắt đầu/hết hạn; yêu cầu bảo hành; đánh giá 1–5 sao |

## 6. Kiến trúc

- Django theo mô hình **MVT** (Model – View – Template), mỗi nghiệp vụ là một app trong `apps/`.
- Phân quyền theo vai trò bằng decorator `role_required` (`apps/accounts/decorators.py`).
- Logic nghiệp vụ tách khỏi view: `apps/repairs/services.py`.
- CSDL mặc định SQLite (đổi sang MySQL/PostgreSQL qua biến `DATABASE_URL`).
- Kiểm thử tự động: `tests/test_workflow.py` (chạy `python manage.py test`).
