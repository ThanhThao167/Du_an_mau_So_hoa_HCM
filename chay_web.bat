@echo off
title Web tra cuu tu lieu - Khong gian van hoa HCM
cd /d "%~dp0"

rem Tim Python da cai (bo qua ban loi cua Microsoft Store)
set "PY="
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%D\python.exe" set "PY=%%D\python.exe"
if not defined PY set "PY=python"

"%PY%" -c "import streamlit, sqlalchemy, pymysql, qrcode" >nul 2>&1
if errorlevel 1 (
    echo Dang cai thu vien lan dau, vui long cho...
    "%PY%" -m pip install -r requirements.txt
)

echo.
echo Trang web se tu mo trong trinh duyet. Giu cua so nay mo trong luc dung.
echo Muon dien thoai quet ma QR: mo trang bang dia chi "Network URL" ben duoi.
echo Tat web: nhan Ctrl+C roi dong cua so.
echo.
"%PY%" -m streamlit run streamlit_app.py --server.headless false
pause
