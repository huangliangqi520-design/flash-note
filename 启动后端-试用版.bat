@echo off
chcp 65001 >nul
echo ========================================
echo   FlashNote Backend v1.0 (试用版)
echo ========================================
echo.

cd /d C:\Users\03754\.openclaw\workspace\projects\flash-note\backend

echo 正在启动后端服务...
python main_v2.py

pause
