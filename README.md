# Garage Web – Website quản lý dịch vụ sửa chữa ô tô / xe máy

Đồ án môn **Phân tích thiết kế hệ thống**. Website viết bằng **Python + Django**, cơ sở dữ liệu SQLite
(không cần cài thêm gì ngoài Python).

## 🚀 Hướng dẫn chạy từng bước

> Làm lần lượt từ **Bước 1** đến **Bước 5**. Các bước 1–4 chỉ làm **một lần duy nhất** trên mỗi máy.
> Những lần sau chỉ cần xem mục [Những lần chạy sau](#-những-lần-chạy-sau).

### Bước 1. Cài các phần mềm cần thiết (làm 1 lần)

| Phần mềm | Tải ở đâu | Lưu ý khi cài |
|---|---|---|
| **Python 3.10 trở lên** | https://www.python.org/downloads/ | ⚠️ Ở màn hình đầu tiên **tick ô “Add python.exe to PATH”** rồi mới bấm *Install Now* |
| **Git** | https://git-scm.com/downloads | Cứ bấm *Next* đến hết |
| **VS Code** (khuyên dùng) | https://code.visualstudio.com/ | Cứ bấm *Next* đến hết |

Cài xong thì **khởi động lại máy** (hoặc ít nhất tắt hẳn rồi mở lại VS Code).

**Kiểm tra:** mở VS Code → menu **Terminal → New Terminal** (hoặc phím `` Ctrl + ` ``), gõ:

```bash
python --version
```

- Hiện `Python 3.x.x` → OK.
- Báo lỗi `'python' is not recognized` → gõ `py --version`. Nếu lệnh này chạy được thì **ở mọi lệnh bên dưới, thay chữ `python` bằng `py`**.
- Cả hai đều lỗi → cài lại Python và nhớ tick **Add python.exe to PATH**.

### Bước 2. Tải code về máy (làm 1 lần)

Trong terminal của VS Code, gõ lần lượt:

```bash
git clone https://github.com/namkhanh333311-hub/PTTKHT-DICH-VU-SUA-CHUA-.git
```

```bash
code PTTKHT-DICH-VU-SUA-CHUA-
```

Lệnh thứ hai mở thư mục dự án trong một cửa sổ VS Code mới (nếu lệnh `code` không chạy được: vào
**File → Open Folder…** và chọn thư mục `PTTKHT-DICH-VU-SUA-CHUA-`).

✅ Mở **đúng thư mục** là khi ở khung Explorer bên trái thấy ngay các file `manage.py`, `run.bat`, `README.md`.

> Không dùng Git? Vào trang GitHub của repo → nút xanh **Code** → **Download ZIP** → giải nén →
> mở thư mục vừa giải nén bằng VS Code.

### Bước 3. Chạy web — chọn **một** trong hai cách

#### 🅰️ Cách nhanh: chạy script (khuyên dùng)

Mở terminal trong VS Code (`` Ctrl + ` ``) rồi gõ:

| Máy | Lệnh |
|---|---|
| Windows | `.\run.bat` |
| macOS / Linux | `bash run.sh` |

(Trên Windows cũng có thể **nhấp đúp file `run.bat`** trong File Explorer.)

Script tự làm hết: tạo môi trường ảo → cài thư viện → tạo cơ sở dữ liệu → nạp dữ liệu mẫu → chạy web.
Lần đầu mất khoảng **1–3 phút** (cần có mạng). Khi thấy dòng

```
Starting development server at http://127.0.0.1:8000/
```

là web đã chạy → chuyển sang **Bước 4**.

#### 🅱️ Cách thủ công: gõ từng lệnh

Dùng khi cách nhanh bị lỗi, hoặc muốn hiểu từng bước. Gõ **lần lượt**, đợi lệnh trước chạy xong mới gõ lệnh sau.

**① Tạo môi trường ảo** (tạo thư mục `venv` chứa thư viện riêng cho dự án):

```bash
python -m venv venv
```

Nếu VS Code hỏi *“We noticed a new environment has been created…”* → bấm **Yes**.

**② Kích hoạt môi trường ảo:**

| Máy | Lệnh |
|---|---|
| Windows | `venv\Scripts\activate` |
| macOS / Linux | `source venv/bin/activate` |

✅ Thành công khi đầu dòng lệnh xuất hiện chữ **`(venv)`**.

> ⚠️ Windows báo lỗi đỏ *“running scripts is disabled on this system”*? Gõ lệnh sau rồi làm lại ②:
> ```bash
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

**③ Cài thư viện:**

```bash
python -m pip install -r requirements.txt
```

> Dùng `python -m pip` thay vì `pip` để tránh lỗi *“pip is not recognized”*.

**④ Tạo cơ sở dữ liệu:**

```bash
python manage.py migrate
```

**⑤ Nạp dữ liệu mẫu** (dịch vụ, phụ tùng, khách hàng, phiếu sửa chữa, tài khoản demo):

```bash
python manage.py seed_demo
```

**⑥ Chạy web:**

```bash
python manage.py runserver
```

### Bước 4. Mở web

Mở trình duyệt (Chrome, Edge…) và vào: **http://127.0.0.1:8000**
(hoặc giữ `Ctrl` và bấm vào link trong terminal).

> ⚠️ **Không tắt terminal** khi đang dùng web — tắt terminal là web dừng.
> Muốn dừng web: bấm vào terminal và nhấn **`Ctrl + C`**.

### Bước 5. Đăng nhập bằng tài khoản demo

Bấm **Đăng nhập** ở góc phải trên. Mật khẩu **tất cả** tài khoản đều là **`123456`**:

| Tài khoản | Vai trò | Vào được những gì |
|---|---|---|
| `khach` | Khách hàng | Xe của tôi (có 1 báo giá đang chờ duyệt), lịch hẹn, lịch sử, hóa đơn, bảo hành |
| `covan` | Cố vấn dịch vụ | Lịch hẹn, tiếp nhận xe, phiếu sửa chữa, hóa đơn & thu tiền, khách hàng |
| `ktv1`, `ktv2` | Kỹ thuật viên | Việc được giao, cập nhật tiến độ |
| `quanly` | Quản lý | Dashboard, thống kê, kho, nhập kho, dịch vụ & giá, nhân viên |
| `admin` | Quản trị hệ thống | Như quản lý + trang quản trị http://127.0.0.1:8000/admin/ |

💡 Muốn mở 2 vai trò cùng lúc (ví dụ cố vấn và khách): dùng thêm một **cửa sổ ẩn danh** (`Ctrl + Shift + N`).

### 🔁 Những lần chạy sau

Mở thư mục dự án bằng VS Code → mở terminal, rồi:

- **Cách nhanh:** gõ lại `.\run.bat` (Windows) hoặc `bash run.sh` (macOS) — lần này chỉ mất vài giây.
- **Cách thủ công:** chỉ cần 2 lệnh:

  | Máy | Lệnh |
  |---|---|
  | Windows | `venv\Scripts\activate` rồi `python manage.py runserver` |
  | macOS / Linux | `source venv/bin/activate` rồi `python manage.py runserver` |

**Lấy code mới nhất** khi nhóm có người cập nhật:

```bash
git pull
```

```bash
python manage.py migrate
```

**Đưa dữ liệu về như ban đầu** (xóa hết dữ liệu đã thêm khi dùng thử):

```bash
python manage.py seed_demo --reset
```

### 🆘 Lỗi thường gặp

| Thông báo lỗi | Nguyên nhân & cách sửa |
|---|---|
| `'python' is not recognized…` | Python chưa có trong PATH. Thử dùng `py` thay cho `python`. Vẫn lỗi → cài lại Python, **tick “Add python.exe to PATH”**, khởi động lại VS Code |
| `'pip' is not recognized…` | Dùng `python -m pip install -r requirements.txt` thay cho `pip install …` |
| `running scripts is disabled on this system` | Chạy `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` rồi kích hoạt lại venv. Hoặc ở terminal bấm mũi tên ⌄ cạnh dấu **+** → chọn **Command Prompt** |
| `No module named 'django'` | Chưa kích hoạt môi trường ảo (đầu dòng không có `(venv)`). Kích hoạt lại theo ② |
| `can't open file '…manage.py'` | Terminal không đứng trong thư mục dự án. Mở đúng thư mục bằng **File → Open Folder…** (xem Bước 2) |
| `no such table: …` | Chưa tạo cơ sở dữ liệu → chạy `python manage.py migrate` |
| `Error: That port is already in use.` | Web đang chạy ở terminal khác → tắt terminal đó, hoặc chạy cổng khác: `python manage.py runserver 8080` rồi mở http://127.0.0.1:8080 |
| Đăng nhập báo sai mật khẩu | Chưa nạp dữ liệu mẫu → chạy `python manage.py seed_demo` |
| Web mất giao diện / lỗi lạ sau khi `git pull` | Chạy `python manage.py migrate`, rồi tải lại trang bằng `Ctrl + F5` |
| Muốn làm lại từ đầu | Xóa file `db.sqlite3` (và thư mục `venv` nếu cần), rồi chạy lại Bước 3 |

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
