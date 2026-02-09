@echo off
title 闪记模型部署工具
echo --------------------------------------------------
echo   🦞 小龙虾正在为你一键部署 Small 模型...
echo   (预计下载 500MB，请保持网络畅通)
echo --------------------------------------------------

set "TARGET_DIR=C:\Users\03754\.openclaw\workspace\projects\flash-note\backend\models\small"
if not exist "%TARGET_DIR%" mkdir "%TARGET_DIR%"
cd /d "%TARGET_DIR%"

echo [1/4] 正在拉取配置文件...
curl -k -L -o config.json https://hf-mirror.com/Systran/faster-whisper-small/resolve/main/config.json

echo [2/4] 正在拉取核心模型文件 (466MB)...
curl -k -L -o model.bin https://hf-mirror.com/Systran/faster-whisper-small/resolve/main/model.bin

echo [3/4] 正在拉取分词器...
curl -k -L -o tokenizer.json https://hf-mirror.com/Systran/faster-whisper-small/resolve/main/tokenizer.json

echo [4/4] 正在拉取字典表...
curl -k -L -o vocabulary.txt https://hf-mirror.com/Systran/faster-whisper-small/resolve/main/vocabulary.txt

echo.
echo --------------------------------------------------
echo   ✅ Small 模型部署完成！
echo   现在你可以去运行 [启动闪记后端.bat] 了。
echo --------------------------------------------------
pause
