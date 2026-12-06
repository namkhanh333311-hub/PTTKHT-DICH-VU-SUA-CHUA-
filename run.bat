@echo off
chcp 65001 >nul
REM Chay nhanh tren Windows: nhap dup file nay (hoac go .\run.bat trong terminal)
cd /d %~dp0

REM Tim lenh Python: uu tien "python", neu khong co thi dung "py"
set PY=
python --version >nul 2>&1 && set PY=python
if not defined PY py --version >nul 2>&1 && set PY=py
if not defined PY (
    echo.
    echo [LOI] Khong tim thay Python.
    echo Hay cai Python 3.10+ tai https://www.python.org/downloads/
    echo va TICK o "Add python.exe to PATH" khi cai, sau do chay lai file nay.
    echo.
    pause
    exit /b 1
)

if not exist venv (
    echo [1/4] Tao moi truong ao venv...
    %PY% -m venv venv || (echo [LOI] Khong tao duoc venv. & pause & exit /b 1)
)
call venv\Scripts\activate.bat

echo [2/4] Cai thu vien (lan dau mat 1-3 phut, can co mang)...
python -m pip install -q --disable-pip-version-check -r requirements.txt || (echo [LOI] Cai thu vien that bai, kiem tra ket noi mang. & pause & exit /b 1)

echo [3/4] Tao co so du lieu va du lieu mau...
python manage.py migrate || (pause & exit /b 1)
python manage.py seed_demo

echo.
echo [4/4] Web dang chay tai http://127.0.0.1:8000
echo       Tai khoan demo: khach / covan / ktv1 / quanly / admin - mat khau 123456
echo       Nhan Ctrl+C de dung. KHONG dong cua so nay khi dang dung web.
echo.
start "" http://127.0.0.1:8000
python manage.py runserver
pause
