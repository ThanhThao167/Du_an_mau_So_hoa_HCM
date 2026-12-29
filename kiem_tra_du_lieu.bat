@echo off
title Kiem tra du lieu truoc Moc 2
cd /d "%~dp0"

rem Tim Python da cai (bo qua ban loi cua Microsoft Store)
set "PY="
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%D\python.exe" set "PY=%%D\python.exe"
if not defined PY set "PY=python"

"%PY%" kiem_tra_du_lieu.py
echo.
echo Ket qua da luu vao tep ket_qua_kiem_tra.txt (nop kem truy_van.sql va 3 tep JSON).
pause
