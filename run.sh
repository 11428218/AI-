#!/bin/bash
# AI 繪畫助手 - 啟動腳本

echo "==================================="
echo "   AI 繪畫助手"
echo "==================================="
echo ""

# 檢查 Python 是否安裝
if ! command -v python3 &> /dev/null; then
    echo "❌ 錯誤: 未找到 Python 3"
    exit 1
fi

echo "✅ Python 已安裝"
echo ""

# 安裝依賴
echo "📦 檢查依賴..."
python3 -m pip install -q -r requirements.txt

# 執行程式
echo ""
echo "🚀 啟動應用程式..."
python3 ai_paint_app.py
