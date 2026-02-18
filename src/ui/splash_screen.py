from PyQt5.QtWidgets import QSplashScreen, QProgressBar, QLabel, QVBoxLayout, QWidget, QGraphicsDropShadowEffect
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap, QFont, QColor
import os

class SplashScreen(QSplashScreen):
    def __init__(self, icon_path):
        # Create a pixmap for the splash
        # If icon is small, we might want to create a larger canvas
        self.original_pixmap = QPixmap(icon_path)
        if self.original_pixmap.isNull():
             # Fallback if image not found
             self.original_pixmap = QPixmap(400, 300)
             self.original_pixmap.fill(QColor("#1e1e1e"))
        
        # Scale if too small
        if self.original_pixmap.width() < 300:
             self.original_pixmap = self.original_pixmap.scaled(400, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        super().__init__(self.original_pixmap)
        
        # Set window flags for transparent background if needed, but QSplashScreen handles this
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        self.setEnabled(False)

        # Progress Bar
        self.progress = QProgressBar(self)
        self.progress.setGeometry(0, self.original_pixmap.height() - 30, self.original_pixmap.width(), 20)
        self.progress.setTextVisible(False)
        self.progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background-color: #2d2d2d;
            }
            QProgressBar::chunk {
                background-color: #8b5cf6; 
            }
        """)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)

        # Status Label
        self.label = QLabel(self)
        self.label.setGeometry(10, self.original_pixmap.height() - 60, self.original_pixmap.width() - 20, 25)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("color: white; font-weight: bold; background-color: rgba(0,0,0,100); border-radius: 4px;")
        font = QFont()
        font.setPointSize(10)
        self.label.setFont(font)
        self.label.setText("Starting...")

    def update_progress(self, value, message):
        self.progress.setValue(value)
        self.label.setText(message)
        # Force update
        self.repaint()
        QTimer.singleShot(0, lambda: None)  # Process events
