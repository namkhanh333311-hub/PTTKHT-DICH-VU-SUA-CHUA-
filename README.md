# Garage Web – Website quản lý dịch vụ sửa chữa ô tô / xe máy

Đồ án môn **Phân tích thiết kế hệ thống**. Website viết bằng **Python + Django**, cơ sở dữ liệu SQLite
(không cần cài thêm gì ngoài Python).

## 📦 Yêu cầu

- **Python 3.10** trở lên
- Các thư viện (đã liệt kê trong `requirements.txt`, cài bằng 1 lệnh ở bước 3):

| Thư viện | Dùng để |
|---|---|
| `Django` 5.x | Framework web chính |
| `python-dotenv` | Đọc cấu hình từ file `.env` (không bắt buộc có file này) |
| `dj-database-url` | Cấu hình cơ sở dữ liệu (mặc định SQLite, không cần cài thêm) |
| `Pillow` | Xử lý ảnh xe khi tiếp nhận |

## 🚀 Các bước chạy

Mở terminal tại thư mục dự án (thư mục có file `manage.py`) và chạy lần lượt:

**1. Tạo môi trường ảo** (chỉ làm lần đầu)

```bash
python -m venv venv
```

**2. Kích hoạt môi trường ảo** (làm mỗi lần mở terminal mới)

```bash
venv\Scripts\activate
```

macOS / Linux: `source venv/bin/activate` — thành công khi đầu dòng có chữ `(venv)`.

**3. Cài thư viện** (chỉ làm lần đầu)

```bash
python -m pip install -r requirements.txt
```

**4. Tạo cơ sở dữ liệu** (lần đầu và mỗi khi `git pull` code mới)

```bash
python manage.py migrate
```

**5. Nạp dữ liệu mẫu và tài khoản demo** (chỉ làm lần đầu)

```bash
python manage.py seed_demo
```

**6. Chạy web**

```bash
python manage.py runserver
```

Mở trình duyệt vào **http://127.0.0.1:8000**. Nhấn `Ctrl + C` trong terminal để dừng.

👉 **Những lần sau** chỉ cần bước 2 và bước 6.

> 💡 Cách nhanh: chạy `.\run.bat` (Windows) hoặc `bash run.sh` (macOS / Linux) — script tự làm hết các bước trên.

### Tài khoản demo (mật khẩu đều là `123456`)

| Tài khoản | Vai trò |
|---|---|
| `khach` | Khách hàng |
| `covan` | Cố vấn dịch vụ |
| `ktv1`, `ktv2` | Kỹ thuật viên |
| `quanly` | Quản lý |
| `admin` | Quản trị hệ thống (vào được `/admin/`) |

### Lệnh hữu ích

| Lệnh | Tác dụng |
|---|---|
| `python manage.py seed_demo --reset` | Xóa dữ liệu đã thêm, nạp lại dữ liệu mẫu như ban đầu |
| `python manage.py runserver 8080` | Chạy ở cổng khác nếu cổng 8000 đang bận |
| `python manage.py test` | Chạy kiểm thử |

### Lỗi hay gặp

| Lỗi | Cách sửa |
|---|---|
| `'python' is not recognized` | Dùng `py` thay cho `python` |
| `'pip' is not recognized` | Dùng `python -m pip …` như bước 3 |
| `running scripts is disabled on this system` (PowerShell) | Chạy `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` rồi làm lại bước 2 |
| `No module named 'django'` | Chưa kích hoạt môi trường ảo → làm bước 2 |
| `no such table` | Chạy bước 4 |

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

## ⚙️ Cấu hình (không bắt buộc)

Chạy thử không cần file `.env`. Muốn đổi cấu hình thì sao chép `.env.example` thành `.env`
(`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DATABASE_URL`). Tên, địa chỉ, SĐT garage sửa trong
`config/settings.py` (`GARAGE_NAME`, `GARAGE_ADDRESS`, `GARAGE_PHONE`).
