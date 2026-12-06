@echo off
chcp 65001 >nul
REM Chạy nhanh trên Windows: nhấp đúp file này
cd /d %~dp0
if not exist venv (
    echo [1/4] Tao moi truong ao venv...
    python -m venv venv || (echo Khong tim thay Python. Hay cai Python 3.10+ va tick "Add to PATH". & pause & exit /b 1)
)
call venv\Scripts\activate
echo [2/4] Cai thu vien...
pip install -q -r requirements.txt
echo [3/4] Tao CSDL va du lieu mau...
python manage.py migrate
python manage.py seed_demo
echo [4/4] Mo http://127.0.0.1:8000  (Ctrl+C de dung)
start "" http://127.0.0.1:8000
python manage.py runserver
