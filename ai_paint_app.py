import sys
import os
import requests
import json
import base64
from datetime import datetime
from pathlib import Path

# 修复 Windows 中文编码问题 - 在其他任何操作之前
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                              QHBoxLayout, QTextEdit, QPushButton, QLabel, 
                              QColorDialog, QToolBar, QSizePolicy, QMessageBox, 
                              QSpinBox, QComboBox, QFileDialog)
from PyQt6.QtCore import Qt, QPoint, QThread, pyqtSignal
from PyQt6.QtGui import QPixmap, QPainter, QPen, QColor, QImage, QAction


class ImageGeneratorThread(QThread):
    """背景執行緒生成圖片，避免 UI 凍結"""
    finished = pyqtSignal(bytes)
    error = pyqtSignal(str)
    
    def __init__(self, api_key, prompt, model_name="models/imagen-4.0-generate-001"):
        super().__init__()
        self.api_key = api_key
        self.prompt = prompt
        self.model_name = model_name
        
    def run(self):
        try:
            # 使用 Google Generative AI REST API 调用 Imagen
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:predict"
            
            headers = {
                "Content-Type": "application/json",
            }
            
            payload = {
                "instances": [
                    {
                        "prompt": self.prompt
                    }
                ],
                "parameters": {
                    "sampleCount": 1,
                    "temperature": 0.7,
                    "topP": 0.9,
                }
            }
            
            # 添加 API Key 到 URL
            url_with_key = f"{url}?key={self.api_key}"
            
            response = requests.post(url_with_key, json=payload, headers=headers, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                
                # 从响应中提取图像数据
                if 'predictions' in data and len(data['predictions']) > 0:
                    prediction = data['predictions'][0]
                    
                    if 'bytesBase64Encoded' in prediction:
                        # 图像数据以 Base64 编码
                        image_bytes = base64.b64decode(prediction['bytesBase64Encoded'])
                        self.finished.emit(image_bytes)
                    elif 'image' in prediction:
                        # 尝试其他可能的字段名
                        image_bytes = base64.b64decode(prediction['image'])
                        self.finished.emit(image_bytes)
                    else:
                        self.error.emit("Unable to extract image from API response")
                else:
                    self.error.emit("No predictions returned from API")
            elif response.status_code == 429:
                self.error.emit("API quota exceeded. Please try again later.")
            elif response.status_code == 401:
                self.error.emit("Invalid API key. Please check your configuration.")
            elif response.status_code == 403:
                self.error.emit("Access denied. Imagen API access may be restricted.")
            else:
                error_msg = response.text if response.text else f"HTTP {response.status_code}"
                self.error.emit(f"Error: {error_msg}")
                
        except requests.Timeout:
            self.error.emit("Request timeout. Please try again.")
        except Exception as e:
            self.error.emit(f"Error: {str(e)}")


class DrawingCanvas(QLabel):
    """可繪畫的畫布元件"""
    def __init__(self):
        super().__init__()
        self.setMinimumSize(800, 600)
        self.drawing = False
        self.last_point = QPoint()
        self.pen_color = QColor(Qt.GlobalColor.black)
        self.pen_width = 3
        
        # 初始化畫布
        self.canvas = QPixmap(800, 600)
        self.canvas.fill(Qt.GlobalColor.white)
        self.setPixmap(self.canvas)
        
    def set_pen_color(self, color):
        """設定畫筆顏色"""
        self.pen_color = color
        
    def set_pen_width(self, width):
        """設定畫筆粗細"""
        self.pen_width = width
        
    def mousePressEvent(self, event):
        """滑鼠按下事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drawing = True
            self.last_point = event.pos()
            
    def mouseMoveEvent(self, event):
        """滑鼠移動事件 - 繪畫"""
        if self.drawing and event.buttons() & Qt.MouseButton.LeftButton:
            painter = QPainter(self.canvas)
            pen = QPen(self.pen_color, self.pen_width, Qt.PenStyle.SolidLine, 
                      Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)
            painter.drawLine(self.last_point, event.pos())
            self.last_point = event.pos()
            self.setPixmap(self.canvas)
            painter.end()
            
    def mouseReleaseEvent(self, event):
        """滑鼠釋放事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drawing = False
            
    def add_ai_image(self, image_data):
        """將 AI 生成的圖片添加到畫布上"""
        img = QImage()
        img.loadFromData(image_data)
        
        # 縮放圖片以適應畫布
        scaled_img = img.scaled(400, 400, Qt.AspectRatioMode.KeepAspectRatio, 
                                Qt.TransformationMode.SmoothTransformation)
        
        painter = QPainter(self.canvas)
        # 將圖片繪製在畫布中央偏上的位置
        x = (self.canvas.width() - scaled_img.width()) // 2
        y = 50
        painter.drawImage(x, y, scaled_img)
        self.setPixmap(self.canvas)
        painter.end()
        
    def save_canvas(self, filepath=None):
        """保存畫布為圖片檔"""
        if filepath is None:
            filepath = f"canvas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        success = self.canvas.save(filepath, "PNG")
        return success, filepath
        
    def clear_canvas(self):
        """清空畫布"""
        self.canvas.fill(Qt.GlobalColor.white)
        self.setPixmap(self.canvas)


class AIPaintApp(QMainWindow):
    """主應用程式視窗"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI 繪畫助手")
        self.setGeometry(100, 100, 1200, 700)
        
        # Imagen API Key
        self.api_key = None
        self.conversation_history = []
        self.generator_thread = None
        self.generated_images = []  # 保存生成的圖片
        
        # 載入 API Key
        self.api_key = self.load_api_key()
        
        self.init_ui()
        
    def load_api_key(self):
        """Load Imagen API Key from .env or environment"""
        # Try multiple .env file locations
        env_paths = [
            '.env',
            os.path.join(os.getcwd(), '.env'),
            os.path.expanduser('~/.env')
        ]
        
        for env_file in env_paths:
            try:
                if os.path.exists(env_file):
                    with open(env_file, 'r', encoding='utf-8') as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith('#'):
                                # Try IMAGEN_API_KEY first (priority)
                                if line.startswith('IMAGEN_API_KEY='):
                                    key = line.split('=', 1)[1].strip().strip('"\'')
                                    if key and len(key) > 5:
                                        return key
                                # Fall back to GEMINI_API_KEY
                                elif line.startswith('GEMINI_API_KEY='):
                                    key = line.split('=', 1)[1].strip().strip('"\'')
                                    if key and len(key) > 5:
                                        return key
            except Exception:
                pass
        
        # Try environment variables
        api_key = os.getenv('IMAGEN_API_KEY')
        if api_key and len(api_key) > 5:
            return api_key
        
        api_key = os.getenv('GEMINI_API_KEY')
        if api_key and len(api_key) > 5:
            return api_key
        
        return None
        
    def init_ui(self):
        """初始化使用者介面"""
        # 建立中央元件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # 左側：繪畫畫布區域
        canvas_layout = QVBoxLayout()
        
        # 工具欄
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        
        # Color selection button
        color_action = QAction("Color", self)
        color_action.triggered.connect(self.choose_color)
        toolbar.addAction(color_action)
        
        # Clear canvas button
        clear_action = QAction("Clear", self)
        clear_action.triggered.connect(self.clear_canvas)
        toolbar.addAction(clear_action)
        
        # Save image button
        save_action = QAction("Save", self)
        save_action.triggered.connect(self.save_canvas)
        toolbar.addAction(save_action)
        
        # Pen width options
        toolbar.addSeparator()
        toolbar.addWidget(QLabel(" Width: "))
        
        self.width_spinbox = QSpinBox()
        self.width_spinbox.setMinimum(1)
        self.width_spinbox.setMaximum(50)
        self.width_spinbox.setValue(3)
        self.width_spinbox.valueChanged.connect(lambda val: self.canvas.set_pen_width(val))
        toolbar.addWidget(self.width_spinbox)
        
        thin_action = QAction("Thin", self)
        thin_action.triggered.connect(lambda: self.set_pen_width(2))
        toolbar.addAction(thin_action)
        
        medium_action = QAction("Medium", self)
        medium_action.triggered.connect(lambda: self.set_pen_width(5))
        toolbar.addAction(medium_action)
        
        thick_action = QAction("Thick", self)
        thick_action.triggered.connect(lambda: self.set_pen_width(10))
        toolbar.addAction(thick_action)
        
        # 畫布
        self.canvas = DrawingCanvas()
        canvas_layout.addWidget(self.canvas)
        
        # 右側：AI 聊天機器人區域
        chat_layout = QVBoxLayout()
        chat_layout.setContentsMargins(10, 10, 10, 10)
        
        # Chat display area
        chat_label = QLabel("AI Image Generator")
        chat_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        chat_layout.addWidget(chat_label)
        
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setMaximumWidth(350)
        self.chat_display.setStyleSheet("background-color: #f0f0f0; padding: 10px;")
        chat_layout.addWidget(self.chat_display)
        
        # 顯示狀態訊息
        if not self.api_key:
            self.chat_display.setHtml("""
            <p style="color: orange;"><b>Warning: API Key not configured</b></p>
            <p>Please create a .env file with:</p>
            <code>GEMINI_API_KEY=your_key</code>
            <p><br>Drawing features are available.</p>
            """)
        else:
            self.chat_display.setHtml("""
            <p style="color: green;"><b>OK: Imagen image generation ready!</b></p>
            <p>Enter your description to generate images.</p>
            """)
        
        # Model selection
        model_label = QLabel("Model:")
        chat_layout.addWidget(model_label)
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "models/imagen-4.0-generate-001",
            "models/imagen-4.0-ultra-generate-001",
            "models/imagen-4.0-fast-generate-001",
            "models/gemini-2.5-flash"
        ])
        chat_layout.addWidget(self.model_combo)
        
        # Input area
        self.input_box = QTextEdit()
        self.input_box.setMaximumHeight(80)
        self.input_box.setMaximumWidth(350)
        self.input_box.setPlaceholderText("Enter your description, e.g.: A blue dinosaur walking in a forest")
        chat_layout.addWidget(self.input_box)
        
        # Generate button
        self.send_button = QPushButton("Generate Image")
        self.send_button.setMaximumWidth(350)
        self.send_button.clicked.connect(self.generate_image)
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-size: 14px;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        
        # Batch generate button
        self.batch_button = QPushButton("Generate 3")
        self.batch_button.setMaximumWidth(350)
        self.batch_button.clicked.connect(self.batch_generate)
        self.batch_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                font-size: 12px;
                padding: 8px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        
        # 如果沒有 API，禁用按鈕
        if not self.api_key:
            self.send_button.setEnabled(False)
            self.batch_button.setEnabled(False)
        
        chat_layout.addWidget(self.send_button)
        chat_layout.addWidget(self.batch_button)
        
        # 組合佈局
        main_layout.addLayout(canvas_layout, 3)
        main_layout.addLayout(chat_layout, 1)
        
    def set_pen_width(self, width):
        """Set pen width"""
        self.canvas.set_pen_width(width)
        self.width_spinbox.setValue(width)
        
    def choose_color(self):
        """Open color picker dialog"""
        color = QColorDialog.getColor()
        if color.isValid():
            self.canvas.set_pen_color(color)
            
    def save_canvas(self):
        """Save canvas as image"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, 
            "保存圖片", 
            f"canvas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
            "PNG Files (*.png);;JPEG Files (*.jpg)"
        )
        
        if filepath:
            success, saved_path = self.canvas.save_canvas(filepath)
            if success:
                QMessageBox.information(self, "Success", f"Image saved to: {saved_path}")
            else:
                QMessageBox.warning(self, "Failed", "Cannot save image")
            
    def clear_canvas(self):
        """清空畫布"""
        self.canvas.clear_canvas()
        
    def generate_image(self):
        """根據使用者輸入生成 AI 圖片"""
        if not self.api_key:
            QMessageBox.warning(self, "Error", "Imagen feature not configured. Check your API key.")
            return
            
        user_input = self.input_box.toPlainText().strip()
        if not user_input:
            QMessageBox.warning(self, "提示", "請輸入圖片描述")
            return
            
        # 顯示使用者輸入
        self.chat_display.append(f"<b>You:</b>{user_input}")
        self.input_box.clear()
        self.send_button.setEnabled(False)
        self.batch_button.setEnabled(False)
        self.send_button.setText("Generating...")
        
        # 建立提示詞
        prompt = self.build_prompt(user_input)
        
        # 在背景執行緒中生成圖片
        model_name = self.model_combo.currentText()
        self.generator_thread = ImageGeneratorThread(self.api_key, prompt, model_name)
        self.generator_thread.finished.connect(self.on_image_generated)
        self.generator_thread.error.connect(self.on_generation_error)
        self.generator_thread.start()
        
        # 記錄到對話歷史
        self.conversation_history.append({
            "user": user_input,
            "prompt": prompt,
            "timestamp": datetime.now().isoformat()
        })
    
    def batch_generate(self):
        """批量生成多張圖片"""
        if not self.api_key:
            QMessageBox.warning(self, "Error", "Imagen feature not configured. Check your API key.")
            return
            
        user_input = self.input_box.toPlainText().strip()
        if not user_input:
            QMessageBox.warning(self, "提示", "請輸入圖片描述")
            return
        
        # Notify user
        QMessageBox.information(
            self, 
            "Batch Generation", 
            "Will generate 3 images, each needs to wait.\n\nClick OK to start."
        )
        
        self.chat_display.append(f"<b>Generate 3 images</b><br><b>You:</b>{user_input}")
        self.send_button.setEnabled(False)
        self.batch_button.setEnabled(False)
        
        # Clear previous input
        self.input_box.clear()
        
        # 使用不同的提示詞變化生成多張圖片
        variations = [
            user_input,
            f"{user_input}, high quality, detailed",
            f"{user_input}, artistic style, 4K"
        ]
        
        # 由於 API 限制，這裡只生成第一張，用戶可以多次點擊生成
        QMessageBox.information(
            self,
            "Info",
            "Due to API limits, please click 'Generate Image' button multiple times.\n\nHere are three recommended prompt variations:\n\n1. " + variations[0] + "\n2. " + variations[1] + "\n3. " + variations[2]
        )
        
        self.send_button.setEnabled(True)
        self.batch_button.setEnabled(True)
        
    def on_image_generated(self, image_data):
        """Image generation completed"""
        # 將圖片添加到畫布
        self.canvas.add_ai_image(image_data)
        self.generated_images.append({
            "data": image_data,
            "timestamp": datetime.now().isoformat()
        })
        
        self.chat_display.append(f"<b>AI:</b>Image generated and added to canvas!")
        
        self.send_button.setEnabled(True)
        self.batch_button.setEnabled(True)
        self.send_button.setText("Generate Image")
        
    def on_generation_error(self, error_msg):
        """Image generation failed"""
        self.chat_display.append(f"<b>Error:</b>{error_msg}")
        self.send_button.setEnabled(True)
        self.batch_button.setEnabled(True)
        self.send_button.setText("Generate Image")
            
    def build_prompt(self, user_input):
        """Build prompt from conversation history"""
        # Check for context keywords like "last", "before", etc
        context_keywords = ["last", "before", "previous", "earlier", "it", "change"]
        has_context = any(keyword in user_input.lower() for keyword in context_keywords)
        
        if has_context and self.conversation_history:
            # Reference previous prompt
            last_prompt = self.conversation_history[-1]["prompt"]
            prompt = f"{last_prompt}, {user_input}"
        else:
            # Add descriptive prompt for better results
            prompt = f"{user_input}. High quality, detailed, high resolution image."
            
        return prompt


def main():
    app = QApplication(sys.argv)
    window = AIPaintApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
