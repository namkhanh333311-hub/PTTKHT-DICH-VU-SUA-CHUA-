#!/usr/bin/env bash
# Chạy nhanh trên macOS / Linux:  bash run.sh
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
if [ ! -d venv ]; then
  echo "[1/4] Tạo môi trường ảo venv..."
  $PY -m venv venv
fi
source venv/bin/activate
echo "[2/4] Cài thư viện..."
pip install -q -r requirements.txt
echo "[3/4] Tạo CSDL và dữ liệu mẫu..."
python manage.py migrate
python manage.py seed_demo
echo "[4/4] Mở http://127.0.0.1:8000  (Ctrl+C để dừng)"
python manage.py runserver
