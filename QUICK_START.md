# AI Paint App - 快速启动指南

## 最简单的启动方式

### 方式 1：直接运行批处理文件（推荐）
在文件管理器中双击：
```
run_app.bat
```

### 方式 2：命令行运行
```bash
python ai_paint_app.py
```

### 方式 3：使用启动脚本
```bash
python start.py
```

---

## 重要提示

⚠️ **不要使用 VS Code Code Runner 直接运行此应用！**
- 避免在编辑器中选中部分代码后按 Ctrl+Alt+N
- 这会导致创建无效的临时文件
- 请使用上面列出的启动方式之一

---

## 应用窗口

启动后会显示一个 1200x700 像素的窗口，分为两部分：

### 左侧：绘画画布
- 可自由绘画
- 支持颜色选择
- 支持笔宽调整（1-50）
- 可保存为 PNG 或 JPEG

### 右侧：AI 图片生成
- 输入图片描述
- 选择 AI 模型
- 生成单张或多张图片
- 显示操作状态和错误信息

---

## 快速键盘快捷键

- **Color** - 打开颜色选择器
- **Clear** - 清空画布
- **Save** - 保存画布
- **Thin/Medium/Thick** - 快速调整笔宽

---

## 支持的 AI 模型

1. **models/imagen-4.0-generate-001** ⭐ 默认
2. **models/imagen-4.0-ultra-generate-001** 高质量
3. **models/imagen-4.0-fast-generate-001** 快速
4. **models/gemini-2.5-flash** 通用

---

## 配置信息

✓ IMAGEN_API_KEY 已配置
✓ GEMINI_API_KEY 已配置
✓ 所有依赖已安装
✓ 应用已验证可运行

---

**祝你使用愉快！**
