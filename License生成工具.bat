@echo off
chcp 65001 >nul
echo ========================================
echo   FlashNote License 生成工具
echo ========================================
echo.

cd /d C:\Users\03754\.openclaw\workspace\projects\flash-note\backend

:menu
echo.
echo 请选择操作：
echo 1. 生成License
echo 2. 验证License
echo 3. 退出
echo.
set /p choice="请输入选项 (1-3): "

if "%choice%"=="1" goto generate
if "%choice%"=="2" goto verify
if "%choice%"=="3" goto end
goto menu

:generate
echo.
set /p device_id="请输入设备ID: "
set /p license_type="请输入License类型 (standard/pro/enterprise，默认standard): "
if "%license_type%"=="" set license_type=standard

echo.
echo 正在生成License...
python -c "from license_generator import LicenseGenerator; key, data = LicenseGenerator.generate_license('%device_id%', '%license_type%', 365); print(f'\n✅ License生成成功！\n\nLicense密钥:\n{key}\n\n类型: {data[\"type\"]}\n有效期至: {data[\"expire_date\"]}\n')"

echo.
pause
goto menu

:verify
echo.
set /p license_key="请输入License密钥: "
set /p device_id="请输入设备ID: "

echo.
echo 正在验证...
python -c "from license_generator import LicenseGenerator; import json; result = LicenseGenerator.verify_license('%license_key%', '%device_id%'); print(f'\n验证结果: {result[\"message\"]}\n')"

echo.
pause
goto menu

:end
echo.
echo 再见！
timeout /t 2 >nul
