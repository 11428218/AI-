# AI Paint Application - 使用指南

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行应用

### 方式 1：命令行运行
```bash
python ai_paint_app.py
```

### 方式 2：双击批处理文件（Windows）
```
run_app.bat
```

### 方式 3：使用启动脚本
```bash
python start.py
```

## 配置

确保 `.env` 文件存在并包含你的 API Key：

```env
IMAGEN_API_KEY=your_imagen_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```

## 功能

### 绘画工具
- **Color** - 选择笔刷颜色
- **Clear** - 清空画布
- **Save** - 保存画布为图片
- **Width** - 调整笔刷宽度（1-50）
- **Thin/Medium/Thick** - 快速切换笔宽

### AI 图片生成
- **Model Selection** - 选择使用的 AI 模型
- **Generate Image** - 生成单张图片
- **Generate 3** - 生成多张图片的提示

## 支持的模型

- `models/imagen-4.0-generate-001` （默认）
- `models/imagen-4.0-ultra-generate-001` （高质量）
- `models/imagen-4.0-fast-generate-001` （快速）
- `models/gemini-2.5-flash` （文本/通用）

## API 优先级

应用会按以下顺序加载 API Key：
1. IMAGEN_API_KEY（优先）
2. GEMINI_API_KEY（备用）

## 故障排除

### 应用无法启动
- 确保 Python 3.7+ 已安装
- 确保所有依赖已安装：`pip install -r requirements.txt`

### 无法生成图片
- 检查 `.env` 文件中的 API Key 是否正确
- 检查 API Key 的配额是否还有剩余
- 确保网络连接正常

### 中文输入问题
- 应用已针对 Windows cp950 编码进行了优化
- 请使用 UTF-8 编码的 .env 文件

## 项目文件

- `ai_paint_app.py` - 主应用程序
- `start.py` - Python 启动脚本
- `run_app.bat` - Windows 批处理启动脚本
- `.env` - 配置文件（包含 API Keys）
- `requirements.txt` - Python 依赖包

## 最后更新

2025年12月31日
