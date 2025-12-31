@echo off
REM AI 繪畫助手 - 啟動腳本

echo ===================================
echo   AI 繪畫助手
echo ===================================
echo.

REM 檢查 Python 是否安裝
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 錯誤: 未找到 Python
    pause
    exit /b 1
)

echo ✅ Python 已安裝
echo.

REM 安裝依賴
echo 📦 檢查依賴...
python -m pip install -q -r requirements.txt

REM 執行程式
echo.
echo 🚀 啟動應用程式...
python ai_paint_app.py

pause
