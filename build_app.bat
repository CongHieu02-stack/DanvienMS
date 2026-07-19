@echo off
chcp 65001 > nul
echo ========================================================
echo   Đang đóng ứng dụng và đóng gói file AnPhuocMS.exe...
echo ========================================================
taskkill /f /im AnPhuocMS.exe > nul 2>&1
pyinstaller AnPhuocMS.spec --noconfirm
echo.
echo ========================================================
echo   ĐÓNG GÓI HOÀN TẤT! File .exe nằm tại dist\AnPhuocMS.exe
echo ========================================================
pause
