@echo off
setlocal
echo --------------------------------------------------
echo   FlashNote Small Model Deploy Tool
echo --------------------------------------------------

set "BASE_DIR=%~dp0"
set "MODEL_DIR=%BASE_DIR%backend\models\small"

if not exist "%MODEL_DIR%" (
    echo Creating directory...
    mkdir "%MODEL_DIR%"
)

cd /d "%MODEL_DIR%"

echo [1/4] Downloading config.json...
curl -k -L -o config.json https://hf-mirror.com/Systran/faster-whisper-small/resolve/main/config.json

echo [2/4] Downloading model.bin (466MB)...
curl -k -L -o model.bin https://hf-mirror.com/Systran/faster-whisper-small/resolve/main/model.bin

echo [3/4] Downloading tokenizer.json...
curl -k -L -o tokenizer.json https://hf-mirror.com/Systran/faster-whisper-small/resolve/main/tokenizer.json

echo [4/4] Downloading vocabulary.txt...
curl -k -L -o vocabulary.txt https://hf-mirror.com/Systran/faster-whisper-small/resolve/main/vocabulary.txt

echo --------------------------------------------------
echo Deployment Complete! Please restart the backend.
echo --------------------------------------------------
pause
