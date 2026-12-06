# Garage Web – Website quản lý dịch vụ sửa chữa ô tô / xe máy

Đồ án môn **Phân tích thiết kế hệ thống**. Website viết bằng **Python + Django**, cơ sở dữ liệu SQLite
(không cần cài thêm gì ngoài Python).

## 🚀 Cách chạy (chỉ cần cài Python 3.10 trở lên)

> Tải Python tại https://www.python.org/downloads/ — khi cài trên Windows nhớ tick **“Add Python to PATH”**.

### Cách 1 – Một cú nhấp

- **Windows:** nhấp đúp file `run.bat`
- **macOS / Linux:** mở Terminal trong thư mục dự án và chạy `bash run.sh`

Script tự tạo môi trường ảo, cài thư viện, tạo CSDL, nạp dữ liệu mẫu và mở website tại
**http://127.0.0.1:8000**. Lần sau chạy lại vẫn dùng đúng file đó.

### Cách 2 – Gõ lệnh từng bước

```bash
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
python manage.py migrate         # tạo cơ sở dữ liệu
python manage.py seed_demo       # nạp dữ liệu mẫu + tài khoản demo
python manage.py runserver       # chạy web tại http://127.0.0.1:8000
```

Nhấn `Ctrl + C` để dừng server.

## 👤 Tài khoản demo (mật khẩu đều là `123456`)

| Tài khoản | Vai trò | Sau khi đăng nhập vào |
|---|---|---|
| `khach` | Khách hàng | Xe của tôi – có 1 báo giá đang chờ duyệt |
| `covan` | Cố vấn dịch vụ | Phiếu sửa chữa, lịch hẹn, hóa đơn |
| `ktv1`, `ktv2` | Kỹ thuật viên | Việc được giao |
| `quanly` | Quản lý | Dashboard, thống kê, kho, nhân viên |
| `admin` | Quản trị hệ thống | Như quản lý + trang quản trị `/admin/` |

Muốn xóa sạch và nạp lại dữ liệu mẫu: `python manage.py seed_demo --reset`

## 🧭 Kịch bản demo gợi ý (khi bảo vệ đồ án)

1. **Khách vãng lai** mở trang chủ → *Bảng giá* → *Đặt lịch* (nhập tên, SĐT, biển số).
2. **covan** → *Lịch hẹn* → *Xác nhận* → *Tiếp nhận* → phiếu sửa chữa được tạo.
3. Trong phiếu: thêm dịch vụ, phụ tùng (kho tự trừ), chọn kỹ thuật viên → *Gửi báo giá* → *In báo giá*.
4. **khach** → *Xe của tôi* → *Xem & duyệt báo giá* → *Đồng ý sửa*.
5. **ktv1** → *Việc được giao* → cập nhật tiến độ 50% → *Hoàn thành*.
6. **covan** → *Lập hóa đơn* (giảm giá, VAT) → *Thu tiền* → *Giao xe* (tự tạo bảo hành) → *In hóa đơn*.
7. **khach** → *Lịch sử* → *Đánh giá*; *Bảo hành* → gửi yêu cầu bảo hành.
8. **quanly** → *Dashboard*, *Thống kê* (doanh thu theo tháng, dịch vụ/phụ tùng bán chạy, hiệu suất KTV),
   *Nhập kho*, *Dịch vụ & giá*, *Nhân viên*.

## ✨ Chức năng

| Vai trò | Chức năng |
|---|---|
| Khách vãng lai | Trang chủ, bảng giá (lọc ô tô / xe máy), đặt lịch, đăng ký |
| Khách hàng | Quản lý xe, đặt / hủy lịch hẹn, duyệt hoặc từ chối báo giá online, theo dõi tiến độ, lịch sử sửa chữa, hóa đơn, bảo hành & yêu cầu bảo hành, đánh giá dịch vụ, đổi thông tin / mật khẩu |
| Cố vấn dịch vụ | Lịch hẹn (lọc, xác nhận, hủy), tiếp nhận xe, quản lý khách hàng & xe, báo giá (dịch vụ + phụ tùng), phân công KTV, ảnh hiện trạng xe, in báo giá, lập hóa đơn, thu tiền nhiều lần, in hóa đơn, giao xe, xử lý bảo hành |
| Kỹ thuật viên | Danh sách việc được giao, cập nhật chẩn đoán, tiến độ (%), hoàn thành |
| Quản lý | Tất cả chức năng cố vấn + dashboard, thống kê theo năm, kho phụ tùng (cảnh báo sắp hết), phiếu nhập kho, nhà cung cấp, dịch vụ & bảng giá, nhân viên, xem đánh giá |

Tài liệu phân tích thiết kế (tác nhân, use case, sơ đồ trạng thái, ERD, bảng dữ liệu):
[`docs/phan-tich-thiet-ke.md`](docs/phan-tich-thiet-ke.md)

## 🗂️ Cấu trúc thư mục

```
config/          cấu hình project (settings, urls, wsgi)
apps/
  accounts/      đăng nhập, đăng ký, vai trò, nhân viên, lệnh seed_demo
  customers/     khách hàng, xe
  catalog/       dịch vụ, bảng giá, trang công khai
  inventory/     phụ tùng, nhà cung cấp, nhập kho, tồn kho
  appointments/  đặt lịch hẹn
  repairs/       tiếp nhận xe, báo giá, phiếu sửa chữa, tiến độ (services.py: logic nghiệp vụ)
  billing/       hóa đơn, thanh toán
  warranty/      bảo hành, đánh giá
  reports/       dashboard, thống kê
templates/       public/ accounts/ customer/ advisor/ technician/ manager/
static/          css/
tests/           kiểm thử quy trình nghiệp vụ
docs/            tài liệu phân tích thiết kế
media/           ảnh xe khi tiếp nhận (không commit)
```

## 🧪 Kiểm thử

```bash
python manage.py test
```

## ⚙️ Cấu hình (không bắt buộc)

Chạy thử không cần file `.env`. Muốn đổi cấu hình thì sao chép `.env.example` thành `.env`
(`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DATABASE_URL`). Tên, địa chỉ, SĐT garage sửa trong
`config/settings.py` (`GARAGE_NAME`, `GARAGE_ADDRESS`, `GARAGE_PHONE`).

## ❓ Lỗi thường gặp

- **`python` không được nhận diện** (Windows): cài lại Python và tick *Add Python to PATH*, hoặc dùng lệnh `py` thay cho `python`.
- **Cổng 8000 đang bận**: `python manage.py runserver 8080` rồi mở http://127.0.0.1:8080
- **Muốn làm lại từ đầu**: xóa file `db.sqlite3` rồi chạy lại `migrate` và `seed_demo`.
