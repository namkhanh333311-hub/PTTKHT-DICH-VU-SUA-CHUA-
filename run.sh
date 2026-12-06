#!/usr/bin/env bash
# Chạy nhanh trên macOS / Linux:  bash run.sh
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
command -v "$PY" >/dev/null 2>&1 || PY=python
command -v "$PY" >/dev/null 2>&1 || { echo "[LỖI] Không tìm thấy Python. Cài Python 3.10+ tại https://www.python.org/downloads/"; exit 1; }
if [ ! -d venv ]; then
  echo "[1/4] Tạo môi trường ảo venv..."
  "$PY" -m venv venv
fi
source venv/bin/activate
echo "[2/4] Cài thư viện (lần đầu mất 1-3 phút, cần có mạng)..."
python -m pip install -q --disable-pip-version-check -r requirements.txt
echo "[3/4] Tạo cơ sở dữ liệu và dữ liệu mẫu..."
python manage.py migrate
python manage.py seed_demo
echo
echo "[4/4] Web đang chạy tại http://127.0.0.1:8000"
echo "      Tài khoản demo: khach / covan / ktv1 / quanly / admin - mật khẩu 123456"
echo "      Nhấn Ctrl+C để dừng."
python manage.py runserver
