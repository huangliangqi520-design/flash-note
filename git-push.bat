@echo off
chcp 65001 >nul
echo ========================================
echo   Git 版本管理助手
echo ========================================
echo.

cd /d C:\Users\03754\.openclaw\workspace\projects\flash-note

echo [1/4] 检查修改状态...
git status
echo.

echo [2/4] 添加所有修改...
git add .
echo.

set /p commit_msg="请输入本次修改说明: "

echo [3/4] 提交修改...
git commit -m "%commit_msg%"
echo.

echo [4/4] 推送到GitHub...
git push
echo.

echo ========================================
echo   ✅ 版本管理完成！
echo ========================================
pause
