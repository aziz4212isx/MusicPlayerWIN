import sys
import os
import subprocess
import random
import math
import shutil
import requests
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLineEdit, QLabel, QSlider, QListWidget,
                             QListWidgetItem, QMessageBox, QFrame, 
                             QAbstractItemView, QComboBox, QShortcut, QMenu, 
                             QFileDialog, QStackedWidget, QScrollArea, QGraphicsOpacityEffect,
                             QGraphicsDropShadowEffect, QDialog, QFormLayout, QDialogButtonBox, QSpinBox, QCheckBox, QSizePolicy,
                             QSystemTrayIcon, QAction, QStyle)
from PyQt5.QtCore import (Qt, QTimer, QSize, QUrl, QPropertyAnimation, QEasingCurve,
                          QPoint, QPointF, QRect, QRectF, pyqtProperty, QParallelAnimationGroup)
from PyQt5.QtGui import (QIcon, QFont, QPalette, QColor, QKeySequence, QPixmap, 
                         QImage, QPainter, QBrush, QPen, QLinearGradient, QRadialGradient,
                         QTransform, QPainterPath, QBitmap, QFontMetrics)
from PIL import Image, ImageFilter
from io import BytesIO

from src.core.audio_player import AudioPlayer
from src.database.db_manager import DatabaseManager
from src.ui.worker import YouTubeWorker, StreamUrlWorker, DownloadWorker
from src.utils.config import ConfigManager

class MarqueeLabel(QLabel):
    """Label that scrolls text if it's too long"""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.px = 0
        self.scroll_timer = QTimer(self)
        self.scroll_timer.timeout.connect(self.update_position)
        self.separator = "   •   "
        self._text = text
        self.paused = False
        
    def setText(self, text):
        self._text = text
        super().setText(text) # Set for accessibility/sizing
        self.px = 0
        self.update_scrolling()
        
    def text(self):
        return self._text
        
    def resizeEvent(self, event):
        self.update_scrolling()
        super().resizeEvent(event)
        
    def showEvent(self, event):
        self.update_scrolling()
        super().showEvent(event)
        
    def enterEvent(self, event):
        self.paused = True
        
    def leaveEvent(self, event):
        self.paused = False
        
    def update_scrolling(self):
        fm = self.fontMetrics()
        text_width = fm.width(self._text)
        if text_width > self.width():
            if not self.scroll_timer.isActive():
                self.scroll_timer.start(30)
        else:
            self.scroll_timer.stop()
            self.px = 0
            self.update()
            
    def update_position(self):
        if self.paused: return
        self.px += 1
        fm = self.fontMetrics()
        full_text = self._text + self.separator
        text_width = fm.width(full_text)
        if self.px >= text_width:
            self.px = 0
        self.update()
        
    def paintEvent(self, event):
        if not self.scroll_timer.isActive():
            super().paintEvent(event)
            return
            
        painter = QPainter(self)
        fm = self.fontMetrics()
        
        # Draw main text and looped text
        full_text = self._text + self.separator
        text_width = fm.width(full_text)
        
        # Center vertically
        y = (self.height() + fm.ascent() - fm.descent()) // 2
        
        painter.drawText(-self.px, y, full_text)
        painter.drawText(-self.px + text_width, y, full_text)

class ModernBackground(QWidget):
    """Background widget with multiple radial gradients to match HTML design"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, False)
        self.bg_color = QColor("#0a0a0f")
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 1. Base dark background
        painter.fillRect(self.rect(), self.bg_color)
        
        w = self.width()
        h = self.height()
        
        # 2. Radial Gradients (matching HTML)
        # radial-gradient(circle at 20% 30%, rgba(123, 47, 247, 0.15) 0%, transparent 50%)
        g1 = QRadialGradient(w * 0.2, h * 0.3, max(w, h) * 0.5)
        g1.setColorAt(0, QColor(123, 47, 247, 40)) # --accent
        g1.setColorAt(1, Qt.transparent)
        painter.fillRect(self.rect(), QBrush(g1))
        
        # radial-gradient(circle at 80% 70%, rgba(0, 255, 245, 0.1) 0%, transparent 50%)
        g2 = QRadialGradient(w * 0.8, h * 0.7, max(w, h) * 0.5)
        g2.setColorAt(0, QColor(0, 255, 245, 25)) # --primary
        g2.setColorAt(1, Qt.transparent)
        painter.fillRect(self.rect(), QBrush(g2))
        
        # radial-gradient(circle at 50% 50%, rgba(255, 0, 255, 0.08) 0%, transparent 50%)
        g3 = QRadialGradient(w * 0.5, h * 0.5, max(w, h) * 0.5)
        g3.setColorAt(0, QColor(255, 0, 255, 20)) # --secondary
        g3.setColorAt(1, Qt.transparent)
        painter.fillRect(self.rect(), QBrush(g3))
        
        # 3. Grain/Noise overlay (simulated with low opacity dots or image, optional)
        # Skipping noise for performance, but the gradients provide the main "Deep Space" look.

class EQVisualizer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.bar_count = 24
        self.phases = [random.random() * math.pi * 2 for _ in range(self.bar_count)]
        self.speeds = [0.02 + random.random() * 0.04 for _ in range(self.bar_count)]
        self.amplitudes = [0.4 + random.random() * 0.6 for _ in range(self.bar_count)]
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.playing = False
        self.accent = QColor(123, 47, 247)
    def set_playing(self, state):
        self.playing = bool(state)
        if self.playing:
            if not self.timer.isActive():
                self.timer.start(30)
        else:
            self.timer.stop()
            self.update()
    def set_accent_rgb(self, rgb):
        try:
            parts = [int(p.strip()) for p in rgb.split(",")]
            self.accent = QColor(parts[0], parts[1], parts[2])
        except:
            pass
        self.update()
    def _tick(self):
        for i in range(self.bar_count):
            self.phases[i] += self.speeds[i]
        self.update()
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        h = self.height()
        margin = 8
        available_w = w - margin * 2
        bar_w = max(2, int(available_w / self.bar_count))
        x = margin
        base = h - margin
        painter.setPen(Qt.NoPen)
        
        # Gradient for bars (Primary to Secondary)
        gradient = QLinearGradient(0, h, 0, 0)
        gradient.setColorAt(0, QColor("#00fff5")) # --primary
        gradient.setColorAt(1, QColor("#ff00ff")) # --secondary
        
        for i in range(self.bar_count):
            val = (math.sin(self.phases[i]) * 0.5 + 0.5) * self.amplitudes[i]
            bar_h = int((h - margin * 2) * val)
            painter.setBrush(QBrush(gradient))
            painter.drawRoundedRect(x, base - bar_h, bar_w - 2, bar_h, 2, 2)
            x += bar_w

class SettingsDialog(QDialog):
    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config = config_manager
        self.setWindowTitle("Settings")
        self.setMinimumSize(850, 600)  # Increased size to prevent text cutoff
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Form Layout
        form_layout = QFormLayout()
        form_layout.setSpacing(20)
        
        # Title
        title = QLabel("Preferences")
        title.setObjectName("dialogTitle")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title)
        
        # Download Path
        path_layout = QHBoxLayout()
        self.path_input = QLineEdit(self.config.get("download_path", ""))
        self.path_input.setReadOnly(True)
        self.path_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        browse_btn = QPushButton("Browse")
        browse_btn.setCursor(Qt.PointingHandCursor)
        browse_btn.clicked.connect(self.browse_path)
        browse_btn.setFixedWidth(100)
        path_layout.addWidget(self.path_input)
        path_layout.addWidget(browse_btn)
        
        form_layout.addRow("Download Location:", path_layout)
        
        ff_layout = QHBoxLayout()
        self.ffmpeg_input = QLineEdit(self.config.get("ffmpeg_location", ""))
        self.ffmpeg_input.setReadOnly(True)
        self.ffmpeg_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        ff_btn = QPushButton("Browse ffmpeg.exe")
        ff_btn.setCursor(Qt.PointingHandCursor)
        ff_btn.clicked.connect(self.browse_ffmpeg)
        ff_btn.setFixedWidth(140)
        test_btn = QPushButton("Test FFmpeg")
        test_btn.setCursor(Qt.PointingHandCursor)
        test_btn.clicked.connect(self.test_ffmpeg)
        self.ff_status = QLabel("Unknown")
        self.ff_status.setAlignment(Qt.AlignLeft)
        self.ff_status.setMinimumWidth(80)
        test_btn.setFixedWidth(120)
        ff_layout.addWidget(self.ffmpeg_input)
        ff_layout.addWidget(ff_btn)
        ff_layout.addWidget(test_btn)
        ff_layout.addWidget(self.ff_status)
        form_layout.addRow("FFmpeg Location:", ff_layout)
        
        self.auto_accent_cb = QCheckBox("Auto Accent dari Album Art")
        self.auto_accent_cb.setChecked(bool(self.config.get("auto_accent", True)))
        form_layout.addRow(self.auto_accent_cb)
        
        self.auto_mode_cb = QCheckBox("Auto Light/Dark dari Background")
        self.auto_mode_cb.setChecked(bool(self.config.get("auto_mode", True)))
        form_layout.addRow(self.auto_mode_cb)
        
        # Default Theme
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["purple", "blue", "orange", "green", "neon"])
        self.theme_combo.setCurrentText(self.config.get("theme", "purple"))
        form_layout.addRow("Accent Color:", self.theme_combo)

        # Theme Mode
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["dark", "light"])
        self.mode_combo.setCurrentText(self.config.get("theme_mode", "dark"))
        form_layout.addRow("Background Mode:", self.mode_combo)

        self.seek_step_spin = QSpinBox()
        self.seek_step_spin.setRange(5, 60)
        self.seek_step_spin.setSingleStep(5)
        self.seek_step_spin.setValue(int(self.config.get("seek_step_sec", 10) or 10))
        form_layout.addRow("Seek Step (sec):", self.seek_step_spin)
        
        layout.addLayout(form_layout)
        layout.addStretch()
        
        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.save_settings)
        buttons.rejected.connect(self.reject)
        
        # Style buttons
        ok_btn = buttons.button(QDialogButtonBox.Ok)
        ok_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn = buttons.button(QDialogButtonBox.Cancel)
        cancel_btn.setObjectName("cancelButton")
        cancel_btn.setCursor(Qt.PointingHandCursor)
        
        layout.addWidget(buttons)
        
        self.apply_theme()
        # Populate audio outputs/devices
        try:
            self.populate_audio_settings_section()
        except Exception:
            pass

    def populate_audio_settings_section(self):
        outputs = []
        try:
            if isinstance(self.parent(), QMainWindow) and hasattr(self.parent(), "player"):
                outputs = self.parent().player.get_audio_outputs()
        except Exception:
            outputs = []
        self.audio_output_combo = QComboBox()
        self.audio_output_combo.addItem("Default", "")
        for o in outputs:
            self.audio_output_combo.addItem(o.get("description") or o.get("name", ""), o.get("name", ""))
        saved_out = self.config.get("audio_output", "")
        idx = max(0, self.audio_output_combo.findData(saved_out))
        self.audio_output_combo.setCurrentIndex(idx)
        
        self.audio_device_combo = QComboBox()
        self.audio_device_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.audio_device_combo.addItem("Default", "")
        refresh_btn = QPushButton("Refresh")
        refresh_btn.setCursor(Qt.PointingHandCursor)
        default_btn = QPushButton("Set Default")
        default_btn.setCursor(Qt.PointingHandCursor)
        def refresh_devices():
            aout = self.audio_output_combo.currentData()
            devices = []
            try:
                if isinstance(self.parent(), QMainWindow) and hasattr(self.parent(), "player"):
                    devices = self.parent().player.get_audio_devices(aout or "")
            except Exception:
                devices = []
            self.audio_device_combo.clear()
            self.audio_device_combo.addItem("Default", "")
            for d in devices:
                self.audio_device_combo.addItem(d.get("description", d.get("id", "")), d.get("id", ""))
            saved_dev = self.config.get("audio_device_id", "")
            idx_d = max(0, self.audio_device_combo.findData(saved_dev))
            self.audio_device_combo.setCurrentIndex(idx_d)
        self.audio_output_combo.currentIndexChanged.connect(lambda _i: refresh_devices())
        refresh_devices()
        
        # Equalizer
        self.eq_combo = QComboBox()
        self.eq_combo.addItem("None", "")
        eq_presets = []
        try:
            if isinstance(self.parent(), QMainWindow) and hasattr(self.parent(), "player"):
                eq_presets = self.parent().player.get_eq_presets()
        except Exception:
            pass
        for preset in eq_presets:
            self.eq_combo.addItem(preset, preset)
        saved_eq = self.config.get("equalizer_preset", "")
        idx_eq = max(0, self.eq_combo.findData(saved_eq))
        self.eq_combo.setCurrentIndex(idx_eq)

        def set_default_audio():
            try:
                self.audio_output_combo.setCurrentIndex(0)
                self.audio_device_combo.setCurrentIndex(0)
                self.config.set("audio_output", "")
                self.config.set("audio_device_id", "")
                if isinstance(self.parent(), QMainWindow) and hasattr(self.parent(), "player"):
                    self.parent().player.set_audio_output_device("", "")
                    self.parent().update_audio_device_status()
            except Exception:
                pass
        
        # Add rows to the existing form layout
        # Find the QFormLayout in the dialog
        form_layouts = [child for child in self.findChildren(QFormLayout)]
        if form_layouts:
            fl = form_layouts[0]
            fl.addRow("Audio Output:", self.audio_output_combo)
            row = QHBoxLayout()
            row.addWidget(self.audio_device_combo)
            row.addWidget(refresh_btn)
            row.addWidget(default_btn)
            fl.addRow("Audio Device:", row)
            fl.addRow("Equalizer:", self.eq_combo)
        refresh_btn.clicked.connect(lambda: refresh_devices())
        default_btn.clicked.connect(lambda: set_default_audio())

    def apply_theme(self):
        mode = self.config.get("theme_mode", "dark")
        current_theme = self.config.get("theme", "purple")
        
        themes = {
            'purple': '#7b2ff7',
            'blue': '#00fff5',
            'orange': '#ff00ff',
            'green': '#00b894',
            'neon': '#00fff5'
        }
        accent = themes.get(current_theme, '#7b2ff7')
        
        if mode == "light":
            bg_color = "#ffffff"
            text_color = "#2d3436"
            input_bg = "#f5f6fa"
            input_border = "#dcdde1"
            btn_text = "white"
            scroll_bg = "#f5f6fa"
            scroll_handle = "#b2bec3"
            cancel_bg = "#dfe6e9"
            cancel_text = "#2d3436"
            border_light = "rgba(0, 0, 0, 0.1)"
        else:
            bg_color = "#1a1d35" # Match QMsg/Menu bg
            text_color = "#ffffff"
            input_bg = "#0a0a0f"
            input_border = "rgba(255, 255, 255, 0.1)"
            btn_text = "white"
            scroll_bg = "#0a0a0f"
            scroll_handle = "rgba(255, 255, 255, 0.2)"
            cancel_bg = "rgba(255, 255, 255, 0.1)"
            cancel_text = "white"
            border_light = "rgba(255, 255, 255, 0.1)"

        self.setStyleSheet(f"""
            QDialog {{ background-color: {bg_color}; color: {text_color}; font-family: "DM Sans", "Segoe UI", sans-serif; }}
            QLabel {{ color: {text_color}; font-size: 14px; }}
            QLabel#dialogTitle {{ font-size: 20px; font-weight: bold; margin-bottom: 20px; color: {accent}; font-family: "Syne", sans-serif; }}
            
            QLineEdit {{ 
                padding: 10px; 
                border-radius: 8px; 
                background: {input_bg}; 
                color: {text_color}; 
                border: 1px solid {input_border}; 
                min-width: 250px; 
            }}
            QLineEdit:focus {{ border: 1px solid {accent}; }}
            
            QSpinBox {{ 
                padding: 10px; 
                border-radius: 8px; 
                background: {input_bg}; 
                color: {text_color}; 
                border: 1px solid {input_border}; 
                min-width: 120px; 
            }}
            QSpinBox:focus {{ border: 1px solid {accent}; }}
            
            QPushButton {{ 
                padding: 10px 20px; 
                background: {accent}; 
                color: {btn_text}; 
                border-radius: 8px; 
                border: none; 
                font-weight: bold; 
            }}
            QPushButton:hover {{ background: rgba({int(accent[1:3], 16)}, {int(accent[3:5], 16)}, {int(accent[5:7], 16)}, 200); }}
            
            QPushButton#cancelButton {{ background: {cancel_bg}; color: {cancel_text}; border: 1px solid {border_light}; }}
            QPushButton#cancelButton:hover {{ background: rgba(255, 255, 255, 0.2); }}
            
            QComboBox {{ 
                padding: 8px; 
                background: {input_bg}; 
                color: {text_color}; 
                border: 1px solid {input_border}; 
                border-radius: 8px; 
                min-width: 150px; 
            }}
            QComboBox::drop-down {{ border: none; }}
            QComboBox QAbstractItemView {{
                background: {bg_color};
                border: 1px solid {input_border};
                outline: none;
                color: {text_color};
            }}
            QComboBox QAbstractItemView::item {{
                color: {text_color};
                background-color: transparent;
                padding: 8px;
            }}
            QComboBox QAbstractItemView::item:selected {{
                background-color: {accent};
                color: {btn_text};
            }}
            
            QCheckBox {{ color: {text_color}; spacing: 8px; }}
            QCheckBox::indicator {{ width: 18px; height: 18px; border-radius: 4px; border: 1px solid {input_border}; background: {input_bg}; }}
            QCheckBox::indicator:checked {{ background: {accent}; border: 1px solid {accent}; }}
            
            /* Scrollbars */
            QScrollBar:vertical {{
                border: none;
                background: {scroll_bg};
                width: 10px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {scroll_handle};
                min-height: 20px;
                border-radius: 5px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
        """)

    def browse_path(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Download Folder")
        if folder:
            self.path_input.setText(folder)
            
    def browse_ffmpeg(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select ffmpeg.exe", "", "Executable (*.exe);;All Files (*)")
        if file:
            self.ffmpeg_input.setText(os.path.dirname(file))
    
    def test_ffmpeg(self):
        dir_path = self.ffmpeg_input.text().strip()
        candidates = []
        if dir_path:
            candidates.append(os.path.join(dir_path, "ffmpeg.exe"))
            candidates.append(os.path.join(dir_path, "bin", "ffmpeg.exe"))
        which_ff = shutil.which("ffmpeg")
        if which_ff:
            candidates.append(which_ff)
        exe = None
        for p in candidates:
            if p and os.path.exists(p):
                exe = p
                break
        ok = False
        if exe:
            try:
                subprocess.run([exe, "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5, check=True)
                ok = True
            except Exception:
                ok = False
        if ok:
            self.ff_status.setText("OK")
            self.ff_status.setStyleSheet("color: #00b894; font-weight: bold;")
            if not dir_path and exe:
                self.ffmpeg_input.setText(os.path.dirname(exe))
        else:
            self.ff_status.setText("Not Found")
            self.ff_status.setStyleSheet("color: #d63031; font-weight: bold;")
            QMessageBox.warning(self, "FFmpeg", "FFmpeg tidak ditemukan. Silakan pilih ffmpeg.exe secara manual.")
            
    def save_settings(self):
        self.config.set("download_path", self.path_input.text())
        self.config.set("theme", self.theme_combo.currentText())
        self.config.set("theme_mode", self.mode_combo.currentText())
        self.config.set("seek_step_sec", int(self.seek_step_spin.value()))
        self.config.set("ffmpeg_location", self.ffmpeg_input.text())
        self.config.set("auto_accent", bool(self.auto_accent_cb.isChecked()))
        self.config.set("auto_mode", bool(self.auto_mode_cb.isChecked()))
        # Save audio selections
        try:
            self.config.set("audio_output", self.audio_output_combo.currentData())
            self.config.set("audio_device_id", self.audio_device_combo.currentData())
            
            eq_preset = self.eq_combo.currentData()
            self.config.set("equalizer_preset", eq_preset)
            if isinstance(self.parent(), QMainWindow) and hasattr(self.parent(), "player"):
                self.parent().player.set_eq_preset_by_name(eq_preset)
        except Exception:
            pass
        self.accept()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YouTube Music Player")
        self.setGeometry(100, 50, 1400, 850)
        
        # Initialize Core Components
        self.player = AudioPlayer()
        self.db = DatabaseManager()
        self.config = ConfigManager()
        
        # State
        self.current_playlist = []
        self.current_index = -1
        self.is_loading_stream = False
        self.is_playing = False
        self.is_dragging_slider = False
        self.repeat_mode = 0  # 0: None, 1: All, 2: One
        self.shuffle_mode = False
        self.playback_rate = 1.0
        self.sidebar_collapsed = False
        self.current_theme = self.config.get("theme", "purple")
        self.current_bg_style = self.config.get("bg_style", "gradient")
        self.auto_accent = bool(self.config.get("auto_accent", True))
        self.auto_mode = bool(self.config.get("auto_mode", True))
        self.dynamic_accent_hex = None
        self.dynamic_bg_luma = None
        self.current_track_title = ""
        self.now_playing_title_raw = "Ready to Play"
        self.seek_step_sec = int(self.config.get("seek_step_sec", 10) or 10)
        self._buffering_phase = 0
        
        self.PAGE_SIZE = 20
        self.rendered_items_count = 0
        self.load_more_btn = None

        self.playlist_filter_text = ""
        self.filtered_playlist_indices = None
        self.current_playlist_title = "Playlist"
        
        # Animation State
        self.rotation_angle = 0
        self.original_album_pixmap = None
        self.rotation_timer = QTimer()
        self.rotation_timer.setInterval(50) # 20 FPS
        self.rotation_timer.timeout.connect(self.rotate_album_art)
        self.glow_phase = 0.0
        self.glow_timer = QTimer()
        self.glow_timer.setInterval(30)
        self.glow_timer.timeout.connect(self.update_album_glow)
        self.ui_scale = self._compute_ui_scale(self.width(), self.height())
        self.tilt_x = 0.0
        self.tilt_y = 0.0
        self.setMouseTracking(True)
        self.bg_shift_x = 0.0
        self.bg_shift_y = 0.0
        self.bg_parallax_strength = 0.25

        # Dynamic Background
        self.current_bg_pixmap = None
        self.default_bg_color = QColor(20, 20, 30)

        # Enable Drag & Drop
        self.setAcceptDrops(True)
        
        # System Tray
        self.tray_icon = None
        self.init_system_tray()
        
        # UI Setup
        self.init_ui()
        self.setup_shortcuts()
        self.apply_modern_theme()
        self.load_playlist()
        self.set_active_nav("Home")
        # Apply saved audio output device
        try:
            aout = self.config.get("audio_output", "")
            dev = self.config.get("audio_device_id", "")
            if aout or dev:
                self.player.set_audio_output_device(aout, dev)
            
            eq_preset = self.config.get("equalizer_preset", "")
            if eq_preset:
                self.player.set_eq_preset_by_name(eq_preset)
        except Exception:
            pass
        
        # Timer for updating UI
        self.timer = QTimer()
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.update_ui)
        self.timer.start()

    def init_system_tray(self):
        """Initialize system tray icon"""
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))
        
        # Tray Menu
        tray_menu = QMenu()
        
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        tray_menu.addSeparator()
        
        self.tray_play_action = QAction("Play/Pause", self)
        self.tray_play_action.triggered.connect(self.toggle_play)
        tray_menu.addAction(self.tray_play_action)
        
        next_action = QAction("Next", self)
        next_action.triggered.connect(self.play_next)
        tray_menu.addAction(next_action)
        
        tray_menu.addSeparator()
        self.tray_audio_menu = QMenu("Audio Device", self)
        self.tray_audio_menu.aboutToShow.connect(self.build_tray_audio_menu)
        tray_menu.addMenu(self.tray_audio_menu)
        
        tray_menu.addSeparator()
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        tray_menu.addAction(about_action)
        
        
        quit_action = QAction("Exit", self)
        quit_action.triggered.connect(self.quit_application)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
        
        # Double click to show
        self.tray_icon.activated.connect(self.on_tray_icon_activated)
        self.build_tray_audio_menu()

    def show_about(self):
        try:
            ver = getattr(self, "app_version", "1.0.0")
            exe = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
            cfg = getattr(self.config, "config_file", "")
            QMessageBox.information(self, "About", f"COBA_MUSIC v{ver}\nExecutable: {exe}\nConfig: {cfg}")
        except Exception:
            QMessageBox.information(self, "About", "COBA_MUSIC")
 
    def build_tray_audio_menu(self):
        if not hasattr(self, "tray_audio_menu") or self.tray_audio_menu is None:
            return
        self.tray_audio_menu.clear()
        default_act = QAction("Default", self)
        default_act.triggered.connect(lambda: self.apply_audio_selection("", ""))
        self.tray_audio_menu.addAction(default_act)
        try:
            outputs = self.player.get_audio_outputs()
        except Exception:
            outputs = []
        for o in outputs:
            name = o.get("name", "")
            desc = o.get("description") or name or "Output"
            sub = QMenu(desc, self)
            devices = []
            try:
                devices = self.player.get_audio_devices(name)
            except Exception:
                devices = []
            if devices:
                for d in devices:
                    act = QAction(d.get("description", d.get("id", "")), self)
                    act.triggered.connect(lambda checked=False, a=name, dev=d.get("id", ""): self.apply_audio_selection(a, dev))
                    sub.addAction(act)
            else:
                act = QAction("Use Default", self)
                act.triggered.connect(lambda checked=False, a=name: self.apply_audio_selection(a, ""))
                sub.addAction(act)
            self.tray_audio_menu.addMenu(sub)
        self.tray_audio_menu.addSeparator()
        refresh = QAction("Refresh Devices", self)
        refresh.triggered.connect(self.build_tray_audio_menu)
        self.tray_audio_menu.addAction(refresh)

    def apply_audio_selection(self, aout, dev):
        try:
            self.config.set("audio_output", aout or "")
            self.config.set("audio_device_id", dev or "")
            self.player.set_audio_output_device(aout or "", dev or "")
            self.update_audio_device_status()
        except Exception:
            pass

    def on_tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            if self.isVisible():
                self.hide()
            else:
                self.show()
                self.activateWindow()

    def quit_application(self):
        self.stop_media()
        if self.tray_icon:
            self.tray_icon.hide()
        QApplication.quit()

    # ==================== DRAG & DROP ====================
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        files = []
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if os.path.isfile(path):
                ext = os.path.splitext(path)[1].lower()
                if ext in ['.mp3', '.wav', '.ogg', '.m4a', '.flac']:
                    files.append(path)
            elif os.path.isdir(path):
                # Recursively find audio files in folder
                for root, dirs, filenames in os.walk(path):
                    for f in filenames:
                        if f.lower().endswith(('.mp3', '.wav', '.ogg', '.m4a', '.flac')):
                            files.append(os.path.join(root, f))
        
        if files:
            local_items = []
            for f in files:
                item = {
                    'id': f, 
                    'title': os.path.basename(f),
                    'webpage_url': f, 
                    'uploader': 'Local File',
                    'duration': 0, 
                    'thumbnail': None,
                    'db_id': None 
                }
                local_items.append(item)
            
            # Ask user: Add to queue or Replace playlist?
            if self.current_playlist:
                reply = QMessageBox.question(
                    self, "Add Files", 
                    "Do you want to add these files to the current playlist or replace it?",
                    QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
                    QMessageBox.Yes
                )
                
                # Yes = Add to Queue (Append)
                if reply == QMessageBox.Yes:
                    self.current_playlist.extend(local_items)
                    self.db.save_playlist(self.current_playlist) # Update DB
                    self.rerender_playlist_view()
                    QMessageBox.information(self, "Added", f"Added {len(local_items)} songs to playlist.")
                
                # No = Replace
                elif reply == QMessageBox.No:
                    self.db.clear_playlist()
                    self.db.save_playlist(local_items)
                    self.load_playlist()
                    self.start_track(0)
            else:
                # If playlist empty, just load and play
                self.db.save_playlist(local_items)
                self.load_playlist()
                self.start_track(0)

    def paintEvent(self, event):
        """Draw dynamic background"""
        painter = QPainter(self)
        
        accent_hex = getattr(self, "accent_color", "#7b2ff7")
        accent_rgb = getattr(self, "accent_rgb", "123, 47, 247")
        if self.current_bg_style == "dynamic" and self.current_bg_pixmap and not self.current_bg_pixmap.isNull():
            # Scale to cover
            scaled = self.current_bg_pixmap.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            
            # Center crop
            x_margin = max(0, (scaled.width() - self.width()) // 2)
            y_margin = max(0, (scaled.height() - self.height()) // 2)
            shift_x = int(x_margin * self.bg_parallax_strength * self.bg_shift_x)
            shift_y = int(y_margin * self.bg_parallax_strength * self.bg_shift_y)
            x = x_margin + shift_x
            y = y_margin + shift_y
            
            painter.drawPixmap(0, 0, scaled, x, y, self.width(), self.height())
            
            base_mode = self.config.get("theme_mode", "dark")
            if getattr(self, "auto_mode", False) and isinstance(getattr(self, "dynamic_bg_luma", None), int):
                mode = "dark" if self.dynamic_bg_luma >= 128 else "light"
            else:
                mode = base_mode
            overlay_color = QColor(255, 255, 255, 190) if mode == "light" else QColor(10, 10, 20, 200)
            painter.fillRect(self.rect(), overlay_color)
        elif self.current_bg_style == "gradient":
            grad = QLinearGradient(0, 0, self.width(), self.height())
            c1 = QColor(self.lighten_color(accent_hex, 10))
            c2 = QColor(self.darken_color(accent_hex, 25))
            grad.setColorAt(0.0, c1)
            grad.setColorAt(1.0, c2)
            painter.fillRect(self.rect(), grad)
        else:
            # solid
            mode = self.config.get("theme_mode", "dark")
            base = QColor(self.darken_color(accent_hex, 35)) if mode == "dark" else QColor(self.lighten_color(accent_hex, 40))
            painter.fillRect(self.rect(), base)
            
    def set_dynamic_background(self, pixmap):
        """Process and set dynamic background from pixmap"""
        if not pixmap or pixmap.isNull():
            self.current_bg_pixmap = None
            self.update()
            return

        # Run in background to avoid UI freeze? 
        # For now, let's do it here, but optimize.
        try:
            # Convert to PIL
            buffer = BytesIO()
            buffer.open()
            pixmap.save(buffer, "PNG")
            buffer.seek(0)
            img = Image.open(buffer)
            img_rgb = img.convert("RGB")
            small = img_rgb.resize((50, 50))
            colors = small.getcolors(50 * 50)
            if colors:
                colors.sort(key=lambda x: x[0], reverse=True)
                _, (r, g, b) = colors[0]
                self.dynamic_accent_hex = f"#{r:02x}{g:02x}{b:02x}"
                self.dynamic_bg_luma = int(0.2126 * r + 0.7152 * g + 0.0722 * b)
            
            # Resize small for performance before blurring
            # No need to blur full 4K image
            img.thumbnail((200, 200)) 
            
            # Apply blur
            img_blurred = img.filter(ImageFilter.GaussianBlur(radius=10))
            
            # Convert back to QPixmap
            buffer_out = BytesIO()
            img_blurred.save(buffer_out, "PNG")
            buffer_out.seek(0)
            
            qimg = QImage()
            qimg.loadFromData(buffer_out.getvalue())
            self.current_bg_pixmap = QPixmap.fromImage(qimg)
            self.update()
            if self.auto_accent or self.auto_mode:
                self.apply_modern_theme()
            
        except Exception as e:
            print(f"Background processing error: {e}")
            self.current_bg_pixmap = None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_now_playing_title()
        if hasattr(self, "album_layout"):
            self.album_layout.setContentsMargins(0, 0, 0, 0)
        self._update_ui_scale()

    def on_album_mouse_move(self, event):
        if not hasattr(self, "album_layout"):
            return
        p = event.pos()
        c = self.album_container.rect().center()
        dx = p.x() - c.x()
        dy = p.y() - c.y()
        max_shift = 8
        sx = max(-max_shift, min(max_shift, int(dx * 0.05)))
        sy = max(-max_shift, min(max_shift, int(dy * 0.05)))
        self.album_layout.setContentsMargins(max(0, sx), max(0, sy), 0, 0)
        if hasattr(self, "album_glow_effect") and self.album_glow_effect:
            self.album_glow_effect.setOffset(sx * 0.3, sy * 0.3)
        self.tilt_x = max(-10.0, min(10.0, dx * 0.05))
        self.tilt_y = max(-10.0, min(10.0, dy * 0.05))
        self.rotate_album_art()
        event.accept()

    def mouseMoveEvent(self, event):
        try:
            center = self.rect().center()
            dx = event.pos().x() - center.x()
            dy = event.pos().y() - center.y()
            self.bg_shift_x = max(-1.0, min(1.0, dx / max(1, self.width() / 2)))
            self.bg_shift_y = max(-1.0, min(1.0, dy / max(1, self.height() / 2)))
            self.update()
        except Exception:
            pass
        super().mouseMoveEvent(event)

    def fade_in_album_art(self):
        target = getattr(self, "album_container", None) or self.album_art_label
        eff = target.graphicsEffect()
        if not isinstance(eff, QGraphicsOpacityEffect):
            eff = QGraphicsOpacityEffect()
            target.setGraphicsEffect(eff)
        anim = QPropertyAnimation(eff, b"opacity")
        anim.setDuration(250)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.start()

    def update_album_glow(self):
        if not hasattr(self, "album_glow_effect") or self.album_glow_effect is None:
            return
        self.glow_phase += 0.08
        base = 28
        amp = 16
        radius = int(base + math.sin(self.glow_phase) * amp)
        self.album_glow_effect.setBlurRadius(radius)
        try:
            parts = [int(p.strip()) for p in getattr(self, "accent_rgb", "123, 47, 247").split(",")]
            a = int(120 + (math.sin(self.glow_phase + 0.8) * 0.5 + 0.5) * 80)
            self.album_glow_effect.setColor(QColor(parts[0], parts[1], parts[2], a))
        except:
            pass

    def _compute_ui_scale(self, w, h):
        base_w = 1400
        s = max(0.8, min(1.5, w / base_w))
        return s

    def _update_ui_scale(self):
        new_scale = self._compute_ui_scale(self.width(), self.height())
        if abs(new_scale - getattr(self, "ui_scale", 1.0)) < 0.02:
            return
        self.ui_scale = new_scale
        self._apply_scaled_components()
        self.apply_modern_theme()
        self.update_audio_device_status()

    def update_audio_device_status(self):
        try:
            aout = self.config.get("audio_output", "") or "Default"
            dev = self.config.get("audio_device_id", "") or "Default"
            text = f"{aout} / {dev}"
            self.device_text_label.setText(text)
        except Exception:
            pass

    def _apply_scaled_components(self):
        s = self.ui_scale
        album_size = max(240, min(420, int(320 * s)))
        if hasattr(self, "album_art_label") and self.album_art_label:
            self.album_art_label.setFixedSize(album_size, album_size)
        if hasattr(self, "album_container") and self.album_container:
            self.album_container.setFixedSize(album_size, album_size)
        small = max(45, min(80, int(55 * s)))
        big = max(60, min(110, int(75 * s)))
        if hasattr(self, "btn_prev_big") and self.btn_prev_big:
            self.btn_prev_big.setFixedSize(small, small)
        if hasattr(self, "btn_play_big") and self.btn_play_big:
            self.btn_play_big.setFixedSize(big, big)
        if hasattr(self, "btn_next_big") and self.btn_next_big:
            self.btn_next_big.setFixedSize(small, small)
        if hasattr(self, "prev_btn") and self.prev_btn:
            size_m = max(35, min(60, int(40 * s)))
            self.prev_btn.setFixedSize(size_m, size_m)
        if hasattr(self, "play_btn") and self.play_btn:
            size_l = max(40, min(70, int(50 * s)))
            self.play_btn.setFixedSize(size_l, size_l)
        if hasattr(self, "stop_btn") and self.stop_btn:
            size_m = max(35, min(60, int(40 * s)))
            self.stop_btn.setFixedSize(size_m, size_m)
        if hasattr(self, "next_btn") and self.next_btn:
            size_m = max(35, min(60, int(40 * s)))
            self.next_btn.setFixedSize(size_m, size_m)
        if hasattr(self, "top_bar") and self.top_bar:
            self.top_bar.setFixedHeight(max(60, min(90, int(70 * s))))
        if hasattr(self, "playlist_layout") and self.playlist_layout:
            self.playlist_layout.setSpacing(max(6, min(14, int(8 * s))))
        if hasattr(self, "device_text_label") and self.device_text_label:
            self.device_text_label.setMinimumWidth(max(90, min(200, int(120 * s))))

    def init_ui(self):
        """Initialize the modern UI layout"""
        central_widget = ModernBackground()
        central_widget.setObjectName("centralWidget") # For styling
        self.setCentralWidget(central_widget)
        
        # Main horizontal layout: Sidebar | Content
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # ==================== SIDEBAR ====================
        self.sidebar = self.create_sidebar()
        
        # ==================== CONTENT AREA ====================
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(32, 32, 32, 0)
        content_layout.setSpacing(32)
        
        # Top Bar: Search/Add + Theme Switcher
        top_bar = self.create_top_bar()
        
        # Middle: Now Playing + Playlist (Side by Side)
        middle_section = self.create_middle_section()
        
        # Bottom: Player Controls
        player_controls = self.create_player_controls()
        
        content_layout.addWidget(top_bar)
        content_layout.addWidget(middle_section, stretch=1)
        content_layout.addWidget(player_controls)
        
        # Add to main layout
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(content_widget, stretch=1)

    def create_sidebar(self):
        """Create modern sidebar with navigation"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(280)  # HTML var(--sidebar-width)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Logo/Title
        logo_frame = QFrame()
        logo_frame.setObjectName("logoFrame")
        logo_frame.setFixedHeight(80)
        logo_layout = QHBoxLayout(logo_frame)
        logo_layout.setContentsMargins(24, 20, 24, 20)
        
        logo_label = QLabel("🎵 YT Music")
        logo_label.setObjectName("logoLabel")
        logo_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        logo_layout.addWidget(logo_label)
        
        # Collapse button
        self.collapse_btn = QPushButton("◀")
        self.collapse_btn.setObjectName("collapseBtn")
        self.collapse_btn.setFixedSize(30, 30)
        self.collapse_btn.clicked.connect(self.toggle_sidebar)
        logo_layout.addWidget(self.collapse_btn)
        
        layout.addWidget(logo_frame)
        
        # Navigation Buttons
        nav_container = QWidget()
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(10, 20, 10, 20)
        nav_layout.setSpacing(5)
        
        self.nav_buttons = {}
        
        nav_items = [
            ("🏠", "Home", self.show_home),
            ("🔍", "Search", self.focus_search),
            ("📁", "Local Files", self.show_local_files),
            ("⭐", "Favorites", self.show_favorites),
            ("📜", "History", self.show_history),
            ("⬇", "Downloads", self.show_downloads),
        ]
        
        for icon, text, callback in nav_items:
            btn = self.create_nav_button(icon, text, callback)
            nav_layout.addWidget(btn)
            self.nav_buttons[text] = btn
        
        nav_layout.addStretch()
        
        # Settings at bottom
        settings_btn = self.create_nav_button("⚙️", "Settings", self.show_settings)
        nav_layout.addWidget(settings_btn)
        self.nav_buttons["Settings"] = settings_btn
        
        layout.addWidget(nav_container)
        
        return sidebar

    def create_nav_button(self, icon, text, callback):
        """Create sidebar navigation button"""
        btn = QPushButton(f"{icon}  {text}")
        btn.setObjectName("navButton")
        btn.setFixedHeight(45)
        btn.setCursor(Qt.PointingHandCursor)
        
        # Wrap callback to handle active state
        def wrapped_callback():
            self.set_active_nav(text)
            callback()
            
        btn.clicked.connect(wrapped_callback)
        
        # Add hover animation
        btn.enterEvent = lambda e: self.animate_button_hover(btn, True)
        btn.leaveEvent = lambda e: self.animate_button_hover(btn, False)
        
        return btn

    def set_active_nav(self, name):
        """Set active navigation button style"""
        for text, btn in self.nav_buttons.items():
            if text == name:
                btn.setProperty("active", True)
            else:
                btn.setProperty("active", False)
            
            # Force style refresh
            btn.style().unpolish(btn)
            btn.style().polish(btn)


    def create_top_bar(self):
        """Create top search/add bar with theme switcher"""
        top_bar = QFrame()
        top_bar.setObjectName("topBar")
        top_bar.setFixedHeight(70)
        self.top_bar = top_bar
        
        layout = QHBoxLayout(top_bar)
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(12)
        
        # Search/Add Section
        self.url_input = QLineEdit()
        self.url_input.setObjectName("searchInput")
        self.url_input.setPlaceholderText("🔍 Search or paste YouTube link (Video, Playlist, Mix)...")
        self.url_input.setToolTip("Supported: YouTube Video, Playlist, Mix, or Search Query")
        self.url_input.setFixedHeight(50)
        self.url_input.returnPressed.connect(self.add_link)
        
        self.add_btn = QPushButton("Add")
        self.add_btn.setObjectName("addButton")
        self.add_btn.setFixedSize(100, 50)
        self.add_btn.clicked.connect(self.add_link)

        self.help_btn = QPushButton("?")
        self.help_btn.setObjectName("helpButton")
        self.help_btn.setFixedSize(50, 50)
        self.help_btn.setCursor(Qt.PointingHandCursor)
        self.help_btn.setToolTip("Click for supported link formats")
        self.help_btn.clicked.connect(self.show_link_help)
        
        # Theme Switcher
        theme_label = QLabel("Theme:")
        theme_label.setObjectName("themeLabel")
        
        self.theme_combo = QComboBox()
        self.theme_combo.setObjectName("themeCombo")
        self.theme_combo.addItems(["🟣 Purple", "🔵 Blue", "🟠 Orange", "🟢 Green", "✨ Neon"])
        self.theme_combo.setFixedSize(120, 40)
        # Set current theme in combo
        theme_map = {"purple": 0, "blue": 1, "orange": 2, "green": 3, "neon": 4}
        self.theme_combo.setCurrentIndex(theme_map.get(self.current_theme, 0))
        self.theme_combo.currentIndexChanged.connect(self.change_theme)
        
        layout.addWidget(self.url_input, stretch=1)
        layout.addWidget(self.add_btn)
        layout.addWidget(self.help_btn)
        
        bg_label = QLabel("BG:")
        bg_label.setObjectName("themeLabel")
        
        self.bg_style_combo = QComboBox()
        self.bg_style_combo.setObjectName("themeCombo")
        self.bg_style_combo.addItems(["Dynamic Blur", "Accent Gradient", "Solid"])
        style_map = {"dynamic": 0, "gradient": 1, "solid": 2}
        self.bg_style_combo.setCurrentIndex(style_map.get(self.current_bg_style, 1))
        self.bg_style_combo.setFixedSize(150, 40)
        self.bg_style_combo.currentIndexChanged.connect(self.change_bg_style)
        layout.addWidget(theme_label)
        layout.addWidget(self.theme_combo)
        layout.addWidget(bg_label)
        layout.addWidget(self.bg_style_combo)
        
        return top_bar

    def show_link_help(self):
        """Show a dialog explaining supported links"""
        msg = QMessageBox(self)
        msg.setWindowTitle("Supported Links")
        
        # Determine text color based on theme mode for better visibility if needed
        # But global stylesheet should handle it. 
        # We'll use a clean formatted text.
        
        text = (
            "<h3>Supported Link Formats</h3>"
            "<p>You can use the following inputs:</p>"
            "<ul>"
            "<li><b>YouTube Video:</b><br><code>https://www.youtube.com/watch?v=...</code><br><code>https://youtu.be/...</code></li>"
            "<li><b>YouTube Playlist:</b><br><code>https://www.youtube.com/playlist?list=...</code></li>"
            "<li><b>YouTube Mix (RD...):</b><br><code>https://www.youtube.com/watch?v=...&list=RD...</code></li>"
            "<li><b>Search Query:</b><br>Just type a song name or artist (e.g., 'Coldplay Yellow')</li>"
            "</ul>"
            "<p><i>Note: Spotify links are not supported directly.</i></p>"
        )
        
        msg.setText(text)
        msg.setIcon(QMessageBox.Information)
        
        # Apply current theme style explicitly if needed, but self.styleSheet() is usually inherited by child dialogs if set on app or window
        # However, QMessageBox sometimes needs its own style tweaks.
        # We will let it inherit the global style we set in apply_theme.
        
        msg.exec_()

    def create_middle_section(self):
        """Create middle section with Now Playing + Playlist"""
        middle = QWidget()
        layout = QHBoxLayout(middle)
        layout.setSpacing(20)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # ========== NOW PLAYING CARD ==========
        now_playing_card = self.create_now_playing_card()
        
        # ========== PLAYLIST CARD ==========
        playlist_card = self.create_playlist_card()
        
        layout.addWidget(now_playing_card, stretch=1)
        layout.addWidget(playlist_card, stretch=3)
        
        return middle

    def create_now_playing_card(self):
        """Create modern Now Playing card with glassmorphism"""
        card = QFrame()
        card.setObjectName("nowPlayingCard")
        card.setMinimumWidth(380)
        card.setMaximumWidth(520)
        self.now_playing_card = card
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 10)
        card.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(30, 40, 30, 40)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        
        # Album Art with rotation effect
        album_container = QWidget()
        album_container.setFixedSize(320, 320)
        album_layout = QVBoxLayout(album_container)
        album_layout.setContentsMargins(0, 0, 0, 0)
        self.album_layout = album_layout
        album_container.setMouseTracking(True)
        
        self.album_art_label = QLabel()
        self.album_art_label.setObjectName("albumArt")
        self.album_art_label.setFixedSize(320, 320)
        self.album_art_label.setAlignment(Qt.AlignCenter)
        self.album_art_label.setText("♪")
        self.album_art_label.setStyleSheet("font-size: 80px; color: rgba(255,255,255,0.2);")
        
        # Add glow effect to album art
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(40)
        glow.setColor(QColor(123, 47, 247, 150))
        glow.setOffset(0, 0)
        self.album_art_label.setGraphicsEffect(glow)
        self.album_glow_effect = glow
        self.album_container = album_container
        self.album_container.mouseMoveEvent = self.on_album_mouse_move
        
        album_layout.addWidget(self.album_art_label)
        layout.addWidget(album_container)
        
        # Song Title
        self.info_label = MarqueeLabel("Ready to Play")
        self.info_label.setObjectName("songTitle")
        self.info_label.setAlignment(Qt.AlignCenter)
        
        # Artist
        self.uploader_label = QLabel("Select a song from playlist")
        self.uploader_label.setObjectName("artistName")
        self.uploader_label.setAlignment(Qt.AlignCenter)
        self.uploader_label.setCursor(Qt.PointingHandCursor)
        self.uploader_label.mousePressEvent = lambda e: self.search_by_current_artist() if e.button() == Qt.LeftButton else None

        self.playback_status_label = QLabel("Idle")
        self.playback_status_label.setObjectName("playbackStatus")
        self.playback_status_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(self.info_label)
        layout.addWidget(self.uploader_label)
        layout.addWidget(self.playback_status_label)
        
        # Big circular play controls
        controls_container = QWidget()
        controls_layout = QHBoxLayout(controls_container)
        controls_layout.setSpacing(15)
        controls_layout.setAlignment(Qt.AlignCenter)
        
        self.btn_prev_big = self.create_circle_button("⏮", 55)
        self.btn_prev_big.clicked.connect(self.play_prev)
        
        self.btn_play_big = self.create_circle_button("▶", 75, primary=True)
        self.btn_play_big.clicked.connect(self.toggle_play)
        
        self.btn_next_big = self.create_circle_button("⏭", 55)
        self.btn_next_big.clicked.connect(self.play_next)
        
        controls_layout.addWidget(self.btn_prev_big)
        controls_layout.addWidget(self.btn_play_big)
        controls_layout.addWidget(self.btn_next_big)
        
        layout.addSpacing(10)
        layout.addWidget(controls_container)
        
        self.eq_visualizer = EQVisualizer()
        self.eq_visualizer.setFixedHeight(40)
        layout.addWidget(self.eq_visualizer)
        layout.addStretch()
        
        return card


    def set_now_playing_title(self, text):
        self.now_playing_title_raw = text or ""
        if hasattr(self, "info_label") and self.info_label is not None:
            self.info_label.setText(str(self.now_playing_title_raw or ""))
            self.info_label.setToolTip(str(self.now_playing_title_raw or ""))
        # Marquee handles sizing, no need for manual fit
        # self._fit_now_playing_title()

    def _split_two_lines_for_width(self, text, metrics, max_width):
        words = (text or "").split(" ")
        if not words:
            return [""]

        if metrics.horizontalAdvance(text) <= max_width:
            return [text]

        line1 = ""
        idx = 0
        while idx < len(words):
            candidate = words[idx] if not line1 else f"{line1} {words[idx]}"
            if metrics.horizontalAdvance(candidate) <= max_width:
                line1 = candidate
                idx += 1
                continue
            break

        if not line1:
            line1 = metrics.elidedText(words[0], Qt.ElideRight, max_width)
            idx = 1

        rest = " ".join(words[idx:]).strip()
        line2 = metrics.elidedText(rest, Qt.ElideRight, max_width) if rest else ""
        return [line1] if not line2 else [line1, line2]

    def _fit_now_playing_title(self):
        if not hasattr(self, "info_label") or self.info_label is None:
            return

        raw = getattr(self, "now_playing_title_raw", "") or ""
        raw = " ".join(str(raw).split())
        if not raw:
            self.info_label.setText("")
            return

        label = self.info_label
        max_width = label.maximumWidth() if label.maximumWidth() > 0 else label.width()
        if label.width() > 0:
            max_width = min(max_width, label.width())
        max_width = max(int(max_width), 10)

        max_size = max(22, min(32, int(max_width / 14)))
        min_size = 14
        best_size = min_size
        best_lines = [raw]

        base_font = label.font()
        base_font.setBold(True)

        for size in range(max_size, min_size - 1, -1):
            f = QFont(base_font)
            f.setPointSize(size)
            m = QFontMetrics(f)
            lines = self._split_two_lines_for_width(raw, m, max_width)
            if all(m.horizontalAdvance(line) <= max_width for line in lines):
                best_size = size
                best_lines = lines
                break

        shown = "\n".join(best_lines)
        label.setStyleSheet(f"font-size: {best_size}px;")
        if label.text() != shown:
            label.setText(shown)

    def create_circle_button(self, text, size, primary=False):
        """Create circular button with hover effects"""
        btn = QPushButton(text)
        btn.setObjectName("circleButtonPrimary" if primary else "circleButton")
        btn.setFixedSize(size, size)
        btn.setCursor(Qt.PointingHandCursor)
        
        # Add click animation
        btn.pressed.connect(lambda: self.animate_button_press(btn, True))
        btn.released.connect(lambda: self.animate_button_press(btn, False))
        
        return btn

    def create_playlist_card(self):
        """Create modern playlist with cards instead of table"""
        card = QFrame()
        card.setObjectName("playlistCard")
        self.playlist_card = card
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        
        # Header
        header = QHBoxLayout()
        self.playlist_title_label = QLabel("Playlist")
        self.playlist_title_label.setObjectName("cardTitle")
        
        self.playlist_count_label = QLabel("0 songs")
        self.playlist_count_label.setObjectName("playlistCount")
        
        clear_all_btn = QPushButton("Clear All")
        clear_all_btn.setObjectName("clearButton")
        clear_all_btn.setFixedHeight(35)
        clear_all_btn.clicked.connect(self.clear_all_playlist)

        remove_played_btn = QPushButton("Remove Played")
        remove_played_btn.setObjectName("clearButton")
        remove_played_btn.setFixedHeight(35)
        remove_played_btn.clicked.connect(self.remove_played_tracks)
        
        header.addWidget(self.playlist_title_label)
        header.addWidget(self.playlist_count_label)
        header.addStretch()
        header.addWidget(remove_played_btn)
        header.addWidget(clear_all_btn)
        
        layout.addLayout(header)

        filter_row = QHBoxLayout()
        self.playlist_filter_edit = QLineEdit()
        self.playlist_filter_edit.setObjectName("playlistFilter")
        self.playlist_filter_edit.setPlaceholderText("Filter playlist...")
        self.playlist_filter_edit.setFixedHeight(35)
        self.playlist_filter_edit.textChanged.connect(self.on_playlist_filter_changed)
        filter_row.addWidget(self.playlist_filter_edit)
        layout.addLayout(filter_row)
        
        # Playlist List (Custom cards)
        scroll_area = QScrollArea()
        scroll_area.setObjectName("playlistScroll")
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.viewport().setAutoFillBackground(False)
        
        self.playlist_container = QWidget()
        self.playlist_container.setObjectName("playlistContainer")
        self.playlist_layout = QVBoxLayout(self.playlist_container)
        self.playlist_layout.setSpacing(8)
        self.playlist_layout.setContentsMargins(0, 0, 10, 0)
        self.playlist_layout.setAlignment(Qt.AlignTop)
        
        scroll_area.setWidget(self.playlist_container)
        
        layout.addWidget(scroll_area)
        
        return card

    def create_playlist_item(self, index, item):
        """Create individual playlist card item matching HTML structure"""
        item_widget = QWidget() # Wrapper to avoid layout issues in list
        
        item_card = QFrame(item_widget)
        item_card.setObjectName("playlistItem") # Maps to .playlist-item
        item_card.setCursor(Qt.PointingHandCursor)
        item_card.setMouseTracking(True)
        item_card.enterEvent = lambda e: self.animate_card_hover(item_card, True)
        item_card.leaveEvent = lambda e: self.animate_card_hover(item_card, False)
        
        # Click event
        item_card.mouseReleaseEvent = lambda e: self.start_track(index)
        
        layout = QHBoxLayout(item_card)
        layout.setContentsMargins(16, 16, 16, 16) # HTML padding: 1rem
        layout.setSpacing(16) # HTML gap: 1rem
        
        # 1. Thumbnail (50x50, radius 8px)
        thumb = QLabel()
        thumb.setObjectName("playlistThumb")
        thumb.setFixedSize(50, 50)
        thumb.setAlignment(Qt.AlignCenter)
        
        # Placeholder style (matches HTML .playlist-thumb)
        thumb.setStyleSheet(f"""
            background: rgba(255,255,255,0.05); 
            border-radius: 8px; 
            color: #9ca3af; 
            font-size: 20px;
        """)
        thumb.setText("🎵") 
        
        # 2. Info Section
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        info_layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel(item['title'])
        title_label.setObjectName("playlistTitle") # .playlist-title
        title_label.setWordWrap(False)
        
        artist_text = item.get('uploader') or item.get('artist') or "Unknown Artist"
        artist_label = QLabel(artist_text)
        artist_label.setObjectName("playlistArtist") # .playlist-artist
        
        info_layout.addWidget(title_label)
        info_layout.addWidget(artist_label)
        
        # 3. Duration / Status
        right_layout = QVBoxLayout()
        right_layout.setAlignment(Qt.AlignCenter)
        
        if index == self.current_index and self.is_playing:
            # Playing indicator
            status_label = QLabel("▶")
            status_label.setObjectName("playlistActiveIcon")
            status_label.setStyleSheet("color: #00fff5; font-size: 14px;")
            right_layout.addWidget(status_label)
        else:
            duration_label = QLabel(self.format_duration(item['duration']))
            duration_label.setObjectName("playlistDuration") # .playlist-duration
            right_layout.addWidget(duration_label)
            
        layout.addWidget(thumb)
        layout.addLayout(info_layout, 1) # Flex 1
        layout.addLayout(right_layout)
        
        # Highlight current playing
        if index == self.current_index:
            item_card.setProperty("active", True)
            
        # Set main layout for wrapper
        wrapper_layout = QVBoxLayout(item_widget)
        wrapper_layout.setContentsMargins(0, 4, 0, 4)
        wrapper_layout.addWidget(item_card)
        
        return item_widget

    def create_player_controls(self):
        """Create bottom player controls bar matching HTML layout"""
        controls_frame = QFrame()
        controls_frame.setObjectName("bottomPlayer")
        controls_frame.setFixedHeight(120)  # HTML var(--player-height) approx
        self.player_controls = controls_frame
        
        # Main Layout (Horizontal Flex)
        layout = QHBoxLayout(controls_frame)
        layout.setContentsMargins(32, 10, 32, 10)
        layout.setSpacing(32)  # HTML gap: 2rem
        
        # 1. Progress Section (Flex: 1)
        progress_section = QWidget()
        progress_section.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        progress_layout = QVBoxLayout(progress_section)
        progress_layout.setContentsMargins(0, 0, 0, 0)
        progress_layout.setSpacing(8)
        
        # Seek Slider (Progress Bar)
        self.seek_slider = QSlider(Qt.Horizontal)
        self.seek_slider.setObjectName("seekSlider")
        self.seek_slider.setRange(0, 1000)
        self.seek_slider.setCursor(Qt.PointingHandCursor)
        self.seek_slider.sliderPressed.connect(self.slider_pressed)
        self.seek_slider.sliderReleased.connect(self.slider_released)
        
        # Time Info
        time_layout = QHBoxLayout()
        self.current_time_label = QLabel("0:00")
        self.current_time_label.setObjectName("timeLabel")
        self.total_time_label = QLabel("0:00")
        self.total_time_label.setObjectName("timeLabel")
        time_layout.addWidget(self.current_time_label)
        time_layout.addStretch()
        time_layout.addWidget(self.total_time_label)
        
        progress_layout.addWidget(self.seek_slider)
        progress_layout.addLayout(time_layout)
        
        layout.addWidget(progress_section, 1) # Flex 1
        
        # 2. Controls Section
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(16) # HTML gap: 1rem
        
        self.shuffle_btn = self.create_control_button("🔀", "Shuffle")
        self.shuffle_btn.clicked.connect(self.toggle_shuffle)
        
        self.prev_btn = self.create_control_button("⏮", "Previous")
        self.prev_btn.clicked.connect(self.play_prev)
        
        self.play_btn = self.create_control_button("▶", "Play", is_play=True) # Special style
        self.play_btn.clicked.connect(self.toggle_play)
        
        self.next_btn = self.create_control_button("⏭", "Next")
        self.next_btn.clicked.connect(self.play_next)
        
        self.repeat_btn = self.create_control_button("🔁", "Repeat: Off")
        self.repeat_btn.clicked.connect(self.toggle_repeat)
        
        controls_layout.addWidget(self.shuffle_btn)
        controls_layout.addWidget(self.prev_btn)
        controls_layout.addWidget(self.play_btn)
        controls_layout.addWidget(self.next_btn)
        controls_layout.addWidget(self.repeat_btn)
        
        layout.addLayout(controls_layout)
        
        # 3. Volume Section
        volume_layout = QHBoxLayout()
        volume_layout.setSpacing(10)
        
        vol_icon = QLabel("🔊")
        vol_icon.setObjectName("controlIcon")
        
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setObjectName("volumeSlider")
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(int(self.config.get("volume", 70) or 70))
        self.volume_slider.setFixedWidth(100)
        self.volume_slider.setCursor(Qt.PointingHandCursor)
        self.volume_slider.valueChanged.connect(self.change_volume)
        self.volume_slider.sliderReleased.connect(self.save_volume_setting)
        self.player.set_volume(self.volume_slider.value())
        
        volume_layout.addWidget(vol_icon)
        volume_layout.addWidget(self.volume_slider)
        
        layout.addLayout(volume_layout)
        
        # 4. Speed Section
        self.speed_combo = QComboBox()
        self.speed_combo.setObjectName("speedCombo")
        self.speed_combo.addItems(["0.5x", "0.75x", "1x", "1.25x", "1.5x", "2x"])
        self.speed_combo.setCurrentIndex(2)
        self.speed_combo.setFixedSize(80, 35)
        self.speed_combo.setCursor(Qt.PointingHandCursor)
        self.speed_combo.currentIndexChanged.connect(self.change_speed)
        
        layout.addWidget(self.speed_combo)
        
        # 5. Extra Actions (Optional - keeping EQ for functionality)
        # HTML has Heart, Download, List. We can map EQ here or keep it.
        # Let's keep EQ but style it minimally or put it in a menu?
        # For now, let's add it as a combo like speed.
        
        self.eq_combo = QComboBox()
        self.eq_combo.setObjectName("speedCombo") # Reuse style
        self.eq_combo.addItem("EQ: Off")
        try:
            eq_presets = self.player.get_eq_presets()
            if eq_presets:
                self.eq_combo.addItems(eq_presets)
        except:
            pass
        self.eq_combo.setFixedSize(100, 35)
        self.eq_combo.currentIndexChanged.connect(self.change_eq)
        
        layout.addWidget(self.eq_combo)

        return controls_frame

    def create_control_button(self, icon, tooltip, is_play=False):
        """Create control button matching HTML styles"""
        btn = QPushButton(icon)
        
        if is_play:
            btn.setObjectName("playButton") # Special gradient style
            btn.setFixedSize(56, 56)
        else:
            btn.setObjectName("controlButton") # Glass style
            btn.setFixedSize(44, 44)
        
        btn.setToolTip(tooltip)
        btn.setCursor(Qt.PointingHandCursor)
        
        # Hover animation setup
        btn.installEventFilter(self)
        
        return btn

    def format_duration(self, seconds):
        """Format duration from seconds to MM:SS"""
        try:
            mins, secs = divmod(int(seconds), 60)
            return f"{mins}:{secs:02d}"
        except:
            return "0:00"

    # ==================== ANIMATIONS ====================
    
    def rotate_album_art(self):
        """Rotate album art animation"""
        if not self.original_album_pixmap: 
            return
            
        self.rotation_angle = (self.rotation_angle + 1) % 360
        
        transform = QTransform()
        transform.rotate(self.rotation_angle)
        transform.shear(self.tilt_x * 0.002, self.tilt_y * 0.002)
        rotated_pixmap = self.original_album_pixmap.transformed(transform, Qt.SmoothTransformation)
        
        # Calculate crop rect to keep it centered and same size
        x = (rotated_pixmap.width() - self.original_album_pixmap.width()) // 2
        y = (rotated_pixmap.height() - self.original_album_pixmap.height()) // 2
        
        # Crop to original size
        final_pixmap = rotated_pixmap.copy(x, y, self.original_album_pixmap.width(), self.original_album_pixmap.height())
        
        self.album_art_label.setPixmap(final_pixmap)

    def animate_button_hover(self, button, entering):
        """Animate button on hover"""
        anim = QPropertyAnimation(button, b"geometry")
        anim.setDuration(200)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        
        current_geo = button.geometry()
        if entering:
            # Slightly expand
            new_geo = QRect(current_geo.x() - 2, current_geo.y() - 1,
                           current_geo.width() + 4, current_geo.height() + 2)
        else:
            # Return to normal
            new_geo = current_geo
        
        anim.setEndValue(new_geo)
        anim.start()

    def animate_card_hover(self, widget, entering):
        anim = QPropertyAnimation(widget, b"geometry")
        anim.setDuration(180)
        anim.setEasingCurve(QEasingCurve.OutQuad)
        g = widget.geometry()
        if entering:
            ng = QRect(g.x() - 3, g.y() - 2, g.width() + 6, g.height() + 4)
        else:
            ng = g
        anim.setEndValue(ng)
        anim.start()

    def animate_button_press(self, button, pressing):
        """Animate button on press"""
        effect = button.graphicsEffect()
        if effect is None:
            effect = QGraphicsOpacityEffect()
            button.setGraphicsEffect(effect)
        
        anim = QPropertyAnimation(effect, b"opacity")
        anim.setDuration(100)
        anim.setEndValue(0.7 if pressing else 1.0)
        anim.start()

    # ==================== THEME SYSTEM ====================
    
    def apply_modern_theme(self):
        """Apply modern theme with current accent color and mode"""
        themes = {
            'purple': '#7b2ff7', # Updated to match HTML --accent
            'blue': '#00fff5',   # Updated to match HTML --primary
            'orange': '#ff00ff', # Updated to match HTML --secondary
            'green': '#00b894',
            'neon': '#00fff5'    # New default style
        }
        
        # Default to purple/neon if theme not found
        current_theme_name = self.current_theme
        if current_theme_name not in themes:
            current_theme_name = 'purple'

        accent = self.dynamic_accent_hex if (getattr(self, "auto_accent", False) and getattr(self, "dynamic_accent_hex", None)) else themes.get(current_theme_name, '#7b2ff7')
        accent_rgb = self.hex_to_rgb(accent)
        self.accent_color = accent
        self.accent_rgb = accent_rgb
        
        # Always default to dark mode for the "Modern/Neon" look unless explicitly light
        base_mode = self.config.get("theme_mode", "dark")
        if getattr(self, "auto_mode", False) and isinstance(getattr(self, "dynamic_bg_luma", None), int):
            mode = "dark" if self.dynamic_bg_luma >= 128 else "light"
        else:
            mode = base_mode
        
        s = getattr(self, "ui_scale", 1.0)
        fs_title = max(18, min(30, int(22 * s)))
        fs_artist = max(12, min(20, int(14 * s)))
        fs_status = max(10, min(16, int(12 * s)))
        fs_card_title = max(18, min(28, int(22 * s)))
        fs_count = max(11, min(16, int(13 * s)))
        seek_h = max(6, min(12, int(8 * s)))
        handle = max(14, min(22, int(18 * s)))
        
        # HTML Color Variables Mapping
        # --bg-dark: #0a0a0f
        # --glass-bg: rgba(255, 255, 255, 0.05)
        # --glass-border: rgba(255, 255, 255, 0.1)
        
        if mode == "light":
            # Keep light mode as is for accessibility, but maybe update accents
            bg_main_start = "rgba(255, 255, 255, 0.95)"
            bg_main_end = "rgba(240, 240, 255, 0.9)"
            bg_sidebar = "rgba(255, 255, 255, 0.85)"
            text_primary = "#2d3436"
            text_secondary = "#636e72"
            border_light = "rgba(0, 0, 0, 0.1)"
            card_bg_start = "rgba(255, 255, 255, 0.6)"
            card_bg_end = "rgba(255, 255, 255, 0.4)"
            input_bg = "rgba(255, 255, 255, 0.6)"
            input_border = "rgba(0, 0, 0, 0.1)"
            hover_bg = "rgba(0, 0, 0, 0.05)"
            logo_bg = "transparent"
            active_bg = f"rgba({accent_rgb}, 0.2)"
            nav_hover = f"rgba({accent_rgb}, 0.1)"
            topbar_bg = "rgba(255, 255, 255, 0.6)"
            now_playing_bg_start = "rgba(255, 255, 255, 0.7)"
            now_playing_bg_end = "rgba(255, 255, 255, 0.5)"
            scrollbar_handle = "rgba(0, 0, 0, 0.2)"
            scrollbar_hover = "rgba(0, 0, 0, 0.3)"
            menu_bg = "#ffffff"
            menu_border = "#e0e0e0"
            qmsg_bg = "#ffffff"
            qmsg_btn_bg = "#f0f0f0"
            qmsg_btn_text = "#333"
            qmsg_btn_border = "#ccc"
            qmsg_btn_hover = "#e0e0e0"
            clear_btn_bg = "rgba(255, 70, 70, 0.1)"
            clear_btn_text = "#d63031"
            clear_btn_border = "rgba(214, 48, 49, 0.3)"
            clear_btn_hover = "rgba(255, 70, 70, 0.2)"
            playlist_item_bg = "rgba(255, 255, 255, 0.6)"
            playlist_item_border = "rgba(0, 0, 0, 0.05)"
            playlist_item_hover_bg = "rgba(255, 255, 255, 0.8)"
            player_bar_bg = "rgba(255, 255, 255, 0.9)"
        else:
            # Match HTML Dark/Glass Theme
            bg_main_start = "#0a0a0f" # --bg-dark
            bg_main_end = "#050508"   # --bg-darker
            
            # Sidebar: background: rgba(10, 10, 15, 0.8); backdrop-filter: blur(20px);
            bg_sidebar = "rgba(10, 10, 15, 0.8)" 
            
            text_primary = "#ffffff" # --text
            text_secondary = "#9ca3af" # --text-dim
            
            border_light = "rgba(255, 255, 255, 0.1)" # --glass-border
            
            card_bg_start = "rgba(255, 255, 255, 0.05)" # --glass-bg
            card_bg_end = "rgba(255, 255, 255, 0.02)"
            
            input_bg = "rgba(10, 10, 15, 0.5)"
            input_border = "rgba(255, 255, 255, 0.1)"
            
            hover_bg = "rgba(255, 255, 255, 0.08)"
            logo_bg = "transparent"
            
            active_bg = f"rgba({accent_rgb}, 0.15)" # Slightly more subtle
            nav_hover = f"rgba({accent_rgb}, 0.1)"
            
            topbar_bg = "rgba(10, 10, 15, 0.6)"
            
            now_playing_bg_start = "rgba(30, 35, 50, 0.4)"
            now_playing_bg_end = "rgba(20, 25, 40, 0.4)"
            
            scrollbar_handle = "rgba(255, 255, 255, 0.2)"
            scrollbar_hover = "rgba(255, 255, 255, 0.3)"
            
            menu_bg = "#0a0a0f"
            menu_border = "#333"
            
            qmsg_bg = "#1a1d35"
            qmsg_btn_bg = "#333"
            qmsg_btn_text = "white"
            qmsg_btn_border = "#555"
            qmsg_btn_hover = "#444"
            
            clear_btn_bg = "rgba(255, 70, 70, 0.15)"
            clear_btn_text = "#ff6b6b"
            clear_btn_border = "rgba(255, 70, 70, 0.2)"
            clear_btn_hover = "rgba(255, 70, 70, 0.25)"
            
            playlist_item_bg = "rgba(255, 255, 255, 0.03)"
            playlist_item_border = "rgba(255, 255, 255, 0.05)"
            playlist_item_hover_bg = "rgba(255, 255, 255, 0.08)"
            
            player_bar_bg = "rgba(5, 5, 8, 0.95)" # Almost opaque for player bar
        
        qss = f"""
        /* ==================== GLOBAL ==================== */
        QMainWindow {{
            background: {bg_main_start};
        }}
        
        QWidget {{
            color: {text_primary};
            font-family: "DM Sans", "Segoe UI", sans-serif;
            font-size: 14px;
        }}
        
        /* ==================== SIDEBAR ==================== */
        #sidebar {{
            background: {bg_sidebar};
            border-right: 1px solid {border_light};
        }}
        
        #logoFrame {{
            background: {logo_bg};
            border-bottom: 1px solid {border_light};
        }}
        
        #logoLabel {{
            color: {accent};
            font-family: "Syne", "Segoe UI", sans-serif;
            font-size: 29px;
            font-weight: 800;
        }}
        
        #collapseBtn {{
            background: transparent;
            border: none;
            color: {text_secondary};
            border-radius: 15px;
            font-size: 12px;
        }}
        
        #collapseBtn:hover {{
            background: {hover_bg};
            color: {accent};
        }}
        
        #navButton {{
            background: transparent;
            color: {text_secondary};
            text-align: left;
            padding-left: 20px;
            border: none;
            border-radius: 12px;
            font-size: 15px;
            font-weight: 500;
            margin: 2px 10px;
        }}
        
        #navButton:hover {{
            background: {nav_hover};
            color: {accent};
        }}
        
        #navButton[active="true"] {{
            background: {active_bg};
            color: {accent};
            border-left: 3px solid {accent};
            padding-left: 17px;
            font-weight: bold;
        }}
        
        /* ==================== TOP BAR ==================== */
        #topBar {{
            background: {topbar_bg};
            border-bottom: 1px solid {border_light};
        }}
        
        #themeLabel {{
            color: {text_secondary};
            font-size: 13px;
        }}
        
        #searchInput {{
            background: {input_bg};
            border: 1px solid {input_border};
            border-radius: 50px;
            padding: 10px 20px;
            color: {text_primary};
            font-size: 14px;
        }}
        
        #searchInput:focus {{
            border: 1px solid {accent};
            background: {hover_bg};
        }}

        #playlistFilter {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 50px;
            padding: 10px 20px 10px 40px; /* Left padding for icon space */
            color: {text_primary};
            font-family: "DM Sans", sans-serif;
            font-size: 14px;
        }}

        #playlistFilter:focus {{
            border: 1px solid {accent};
            background: rgba(255, 255, 255, 0.1);
        }}
        
        #addButton {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {accent}, stop:1 {self.lighten_color(accent, 20)});
            color: white;
            border: none;
            border-radius: 20px;
            font-weight: bold;
            font-size: 14px;
        }}
        
        #addButton:hover {{
            background: {self.lighten_color(accent, 30)};
        }}
        
        #addButton:pressed {{
            background: {self.darken_color(accent, 20)};
        }}
        
        #helpButton {{
            background: transparent;
            color: {text_secondary};
            border: 1px solid {border_light};
            border-radius: 25px;
            font-size: 18px;
            font-weight: bold;
        }}

        #helpButton:hover {{
            background: {hover_bg};
            color: {accent};
            border: 1px solid {accent};
        }}
        
        #themeCombo {{
            background: {input_bg};
            border: 1px solid {border_light};
            border-radius: 8px;
            padding: 5px 10px;
            color: {text_primary};
        }}
        
        #themeCombo::drop-down {{
            border: none;
        }}
        
        #themeCombo QAbstractItemView {{
            background: {menu_bg};
            selection-background-color: {accent};
            border: 1px solid {border_light};
            border-radius: 8px;
            color: {text_primary};
        }}
        
        /* ==================== NOW PLAYING CARD ==================== */
        #nowPlayingCard {{
            background: {now_playing_bg_start};
            border: 1px solid {border_light};
            border-radius: 20px;
        }}
        
        #albumArt {{
            background: rgba(0, 0, 0, 0.4);
            border: 2px solid rgba({accent_rgb}, 0.3);
            border-radius: 10px; 
        }}
        
        #songTitle {{
            color: {text_primary};
            font-size: {fs_title}px;
            font-weight: bold;
        }}
        
        #artistName {{
            color: {text_secondary};
            font-size: {fs_artist}px;
        }}

        #playbackStatus {{
            color: {text_secondary};
            font-size: {fs_status}px;
            letter-spacing: 0.5px;
        }}
        
        #circleButtonPrimary {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {themes['blue']}, stop:1 {themes['orange']});
            color: white;
            border: none;
            border-radius: 35px;
            font-size: 24px;
            font-weight: bold;
        }}
        
        #circleButtonPrimary:hover {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.lighten_color(themes['blue'], 20)}, stop:1 {self.lighten_color(themes['orange'], 20)});
            border: 2px solid rgba(0, 255, 245, 0.4);
        }}
        
        #circleButton {{
            background: {input_bg};
            color: {text_primary};
            border: 1px solid {input_border};
            border-radius: 22px;
            font-size: 14px;
        }}
        
        #circleButton:hover {{
            background: {hover_bg};
            border: 1px solid {accent};
            color: {accent};
        }}
        
        /* ==================== PLAYLIST CARD ==================== */
        #playlistCard {{
            background: transparent;
            border: none;
        }}
        
        #cardTitle {{
            color: {text_primary};
            font-size: {fs_card_title}px;
            font-weight: bold;
        }}
        
        #playlistCount {{
            color: {text_secondary};
            font-size: {fs_count}px;
            margin-left: 10px;
        }}
        
        #clearButton {{
            background: {clear_btn_bg};
            color: {clear_btn_text};
            border: 1px solid {clear_btn_border};
            border-radius: 8px;
            padding: 6px 12px;
            font-size: 12px;
        }}
        
        #clearButton:hover {{
            background: {clear_btn_hover};
        }}
        
        /* Playlist List */
        QListWidget {{
            background: transparent;
            border: none;
            outline: none;
        }}
        
        QListWidget::item {{
            background: {playlist_item_bg};
            border: 1px solid {playlist_item_border};
            border-radius: 10px;
            padding: 8px;
            margin-bottom: 4px;
            color: {text_primary};
        }}
        
        QListWidget::item:hover {{
            background: {playlist_item_hover_bg};
            border: 1px solid {border_light};
        }}
        
        QListWidget::item:selected {{
            background: rgba({accent_rgb}, 0.15);
            border: 1px solid {accent};
        }}
        
        /* ==================== PLAYER CONTROLS (BOTTOM) ==================== */
        #bottomPlayer {{
            background: {player_bar_bg};
            border-top: 1px solid {border_light};
        }}
        
        #timeLabel {{
            color: {text_secondary};
            font-size: 13px;
            font-family: "DM Sans", sans-serif;
        }}

        /* Play Button (Gradient) */
        #playButton {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {themes['blue']}, stop:1 {themes['orange']});
            color: white;
            border: none;
            border-radius: 28px; /* 56px / 2 */
            font-size: 24px;
        }}
        
        #playButton:hover {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.lighten_color(themes['blue'], 20)}, stop:1 {self.lighten_color(themes['orange'], 20)});
            border: 1px solid rgba(255, 255, 255, 0.5);
        }}

        /* Control Buttons (Glass) */
        #controlButton {{
            background: {card_bg_start};
            color: {text_primary};
            border: 1px solid {border_light};
            border-radius: 22px; /* 44px / 2 */
            font-size: 16px;
        }}
        
        #controlButton:hover {{
            background: {hover_bg};
            border: 1px solid {accent};
            color: {accent};
        }}

        #speedCombo {{
            background: {card_bg_start};
            color: {text_primary};
            border: 1px solid {border_light};
            border-radius: 12px;
            padding: 5px 10px;
        }}
        
        #speedCombo::drop-down {{
            border: none;
        }}
        
        #speedCombo QAbstractItemView {{
            background: {menu_bg};
            selection-background-color: {accent};
            color: {text_primary};
            border: 1px solid {border_light};
        }}
        
        /* Seek Slider (Progress Bar) */
        #seekSlider::groove:horizontal {{
            border: none;
            height: 6px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 3px;
        }}
        
        #seekSlider::handle:horizontal {{
            background: {text_primary};
            border: none;
            width: 14px;
            height: 14px;
            margin: -4px 0;
            border-radius: 7px;
        }}
        
        #seekSlider::sub-page:horizontal {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {themes['blue']}, stop:1 {themes['orange']});
            border-radius: 3px;
        }}
        
        /* Volume Slider */
        #volumeSlider::groove:horizontal {{
            border: none;
            height: 6px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 3px;
        }}
        
        #volumeSlider::handle:horizontal {{
            background: white;
            width: 12px;
            height: 12px;
            margin: -3px 0;
            border-radius: 6px;
        }}
        
        #volumeSlider::sub-page:horizontal {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {themes['blue']}, stop:1 {themes['orange']});
            border-radius: 3px;
        }}
        
        #controlButton:hover {{
            color: {accent};
            background: {hover_bg};
        }}
        
        #controlLabel {{
            color: {text_secondary};
            font-weight: bold;
        }}
        
        #controlCombo {{
            background: {input_bg};
            color: {text_primary};
            border: 1px solid {input_border};
            border-radius: 5px;
        }}
        
        #controlIcon {{
            color: {text_secondary};
            font-size: 16px;
        }}
        
        #loadMoreButton {{
            background: transparent;
            border: 2px solid rgba({accent_rgb}, 0.7);
            color: {accent};
            border-radius: 20px;
            font-weight: bold;
            margin: 10px;
            padding: 8px 16px;
        }}
        
        #loadMoreButton:hover {{
            background: rgba({accent_rgb}, 0.15);
        }}
        
        #loadMoreButton:pressed {{
            background: rgba({accent_rgb}, 0.25);
        }}
        
        #playlistScroll {{
            background: transparent;
            border: none;
        }}
        
        QScrollArea {{
            background: transparent;
            border: none;
        }}
        
        #playlistScroll QWidget {{
            background: transparent;
        }}
        
        #playlistContainer {{
            background: transparent;
        }}
        
        #playlistItem {{
            background: transparent;
            border: 1px solid transparent;
            border-radius: 12px;
            margin: 2px 5px;
        }}
        
        #playlistItem:hover {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }}
        
        #playlistItem[active="true"] {{
            background: rgba({accent_rgb}, 0.1);
            border: 1px solid {accent};
        }}
        
        #playlistThumb {{
            background: rgba(255, 255, 255, 0.05);
            border-radius: 8px;
            color: {text_secondary};
        }}
        
        #playlistTitle {{
            color: white;
            font-family: "Syne", sans-serif;
            font-size: 16px;
            font-weight: 700;
            margin-bottom: 4px;
        }}
        
        #playlistArtist {{
            color: rgba(255, 255, 255, 0.6);
            font-family: "DM Sans", sans-serif;
            font-size: 14px;
        }}
        
        #playlistDuration {{
            color: rgba(255, 255, 255, 0.4);
            font-family: "DM Sans", sans-serif;
            font-size: 13px;
        }}

        #thumbnail {{
            background: rgba(0, 0, 0, 0.3);
            border-radius: 8px;
        }}
        
        #itemTitle {{
            color: {text_primary};
            font-size: 14px;
            font-weight: 600;
        }}
        
        #itemSubtitle {{
            color: {text_secondary};
            font-size: 12px;
        }}
        
        #statusIcon {{
            color: {accent};
            font-size: 16px;
        }}
        
        #moreButton {{
            background: transparent;
            color: {text_secondary};
            border: none;
            border-radius: 15px;
            font-size: 18px;
        }}
        
        #moreButton:hover {{
            background: {hover_bg};
            color: {accent};
        }}
        
        /* ==================== PLAYER CONTROLS ==================== */
        /* Duplicate block removed and merged above */
        
        #seekSlider::groove:horizontal {{
            background: {border_light};
            height: {seek_h}px;
            border-radius: 4px;
        }}
        
        #seekSlider::handle:horizontal {{
            background: white;
            width: {handle}px;
            height: {handle}px;
            margin: -5px 0;
            border-radius: {int(handle/2)}px;
        }}
        
        #seekSlider::sub-page:horizontal {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {themes['blue']}, stop:1 {themes['orange']});
            border-radius: 3px;
        }}
        
        #controlButton {{
            background: {input_bg};
            color: {text_primary};
            border: 1px solid {border_light};
            border-radius: 8px;
        }}
        
        #controlButton:hover {{
            background: {hover_bg};
            border: 1px solid {accent};
            color: {accent};
        }}

        #controlButton[toggled="true"] {{
            border: 1px solid {accent};
            color: {accent};
        }}
        
        #controlCombo {{
            background: transparent;
            border: 1px solid {border_light};
            border-radius: 6px;
            padding: 5px;
            color: {text_primary};
        }}
        
        #controlCombo QAbstractItemView {{
            background: {bg_main_end};
            selection-background-color: {accent};
        }}
        
        #controlLabel {{
            color: {text_secondary};
            font-size: {fs_status}px;
        }}
        
        #controlIcon {{
            color: {text_primary};
            font-size: 16px;
        }}
        
        #volumeSlider::groove:horizontal {{
            background: {border_light};
            height: {max(3, min(8, int(4 * s)))}px;
            border-radius: 2px;
        }}
        
        #volumeSlider::handle:horizontal {{
            background: white;
            width: {max(10, min(20, int(12 * s)))}px;
            height: {max(10, min(20, int(12 * s)))}px;
            margin: -4px 0;
            border-radius: {max(5, min(10, int(6 * s)))}px;
        }}
        
        #volumeSlider::sub-page:horizontal {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {themes['blue']}, stop:1 {themes['orange']});
            border-radius: 2px;
        }}
        
        /* ==================== SCROLLBAR ==================== */
        QScrollBar:vertical {{
            background: transparent;
            width: 8px;
            margin: 0;
        }}
        
        QScrollBar::handle:vertical {{
            background: {scrollbar_handle};
            border-radius: 4px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {scrollbar_hover};
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        /* ==================== CONTEXT MENU ==================== */
        QMenu {{
            background: {menu_bg};
            color: {text_primary};
            border: 1px solid {menu_border};
            border-radius: 8px;
            padding: 5px;
        }}
        
        QMenu::item {{
            padding: 8px 20px;
            border-radius: 4px;
        }}
        
        QMenu::item:selected {{
            background: {accent};
        }}
        
        /* ==================== MESSAGE BOX ==================== */
        QMessageBox {{
            background-color: {qmsg_bg};
        }}
        QMessageBox QLabel {{
            color: {text_primary};
            font-size: 14px;
        }}
        QMessageBox QPushButton {{
            background-color: {qmsg_btn_bg};
            color: {qmsg_btn_text};
            border: 1px solid {qmsg_btn_border};
            border-radius: 5px;
            padding: 5px 15px;
            min-width: 80px;
        }}
        QMessageBox QPushButton:hover {{
            background-color: {qmsg_btn_hover};
            border: 1px solid {accent};
        }}
        """
        
        self.setStyleSheet(qss)
        if hasattr(self, "eq_visualizer") and self.eq_visualizer:
            self.eq_visualizer.set_accent_rgb(accent_rgb)
        self.apply_modern_effects()

    def apply_modern_effects(self):
        mode = self.config.get("theme_mode", "dark")
        shadow_alpha = 55 if mode == "light" else 110
        blur = 28
        y = 10

        if hasattr(self, "top_bar") and self.top_bar:
            self._set_shadow(self.top_bar, blur, shadow_alpha, y)
        if hasattr(self, "playlist_card") and self.playlist_card:
            self._set_shadow(self.playlist_card, blur, shadow_alpha, y)
        if hasattr(self, "player_controls") and self.player_controls:
            self._set_shadow(self.player_controls, blur, shadow_alpha, y)
        if hasattr(self, "now_playing_card") and self.now_playing_card:
            self._set_shadow(self.now_playing_card, blur, shadow_alpha, y)

    def _set_shadow(self, widget, blur_radius, alpha, y_offset):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(blur_radius)
        shadow.setColor(QColor(0, 0, 0, alpha))
        shadow.setOffset(0, y_offset)
        widget.setGraphicsEffect(shadow)

    def hex_to_rgb(self, hex_color):
        """Convert hex color to RGB string"""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        return f"{r}, {g}, {b}"

    def lighten_color(self, hex_color, percent):
        """Lighten a hex color by percentage"""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        r = min(255, int(r + (255 - r) * percent / 100))
        g = min(255, int(g + (255 - g) * percent / 100))
        b = min(255, int(b + (255 - b) * percent / 100))
        
        return f"#{r:02x}{g:02x}{b:02x}"

    def darken_color(self, hex_color, percent):
        """Darken a hex color by percentage"""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        r = max(0, int(r * (100 - percent) / 100))
        g = max(0, int(g * (100 - percent) / 100))
        b = max(0, int(b * (100 - percent) / 100))
        
        return f"#{r:02x}{g:02x}{b:02x}"

    def change_theme(self, index):
        """Change color theme"""
        themes = ['purple', 'blue', 'orange', 'green']
        if 0 <= index < len(themes):
            self.current_theme = themes[index]
            self.apply_modern_theme()
    
    def change_bg_style(self, index):
        styles = ['dynamic', 'gradient', 'solid']
        if 0 <= index < len(styles):
            self.current_bg_style = styles[index]
            self.config.set("bg_style", self.current_bg_style)
            self.update()

    # ==================== PLAYLIST MANAGEMENT ====================
    
    def display_playlist(self, items, title_text):
        """Display a list of items in the playlist view"""
        self.current_playlist = items
        self.current_playlist_title = title_text
        self.playlist_title_label.setText(title_text)

        self.playlist_filter_text = ""
        self.filtered_playlist_indices = None
        if hasattr(self, "playlist_filter_edit") and self.playlist_filter_edit is not None:
            self.playlist_filter_edit.blockSignals(True)
            try:
                self.playlist_filter_edit.setText("")
            finally:
                self.playlist_filter_edit.blockSignals(False)

        self.rerender_playlist_view()

    def render_playlist_batch(self):
        """Render next batch of playlist items"""
        if self.load_more_btn:
            self.playlist_layout.removeWidget(self.load_more_btn)
            self.load_more_btn.deleteLater()
            self.load_more_btn = None

        view_indices = self.filtered_playlist_indices
        if view_indices is None:
            view_indices = list(range(len(self.current_playlist)))

        # Empty State
        if not view_indices and self.rendered_items_count == 0:
            empty_container = QWidget()
            empty_layout = QVBoxLayout(empty_container)
            empty_layout.setAlignment(Qt.AlignCenter)
            
            icon_label = QLabel("🎵")
            icon_label.setStyleSheet("font-size: 48px; color: gray; margin-bottom: 10px;")
            icon_label.setAlignment(Qt.AlignCenter)
            
            text_label = QLabel("Playlist is empty\nDrag & drop files here to play")
            text_label.setStyleSheet("font-size: 16px; color: gray;")
            text_label.setAlignment(Qt.AlignCenter)
            
            empty_layout.addWidget(icon_label)
            empty_layout.addWidget(text_label)
            self.playlist_layout.addWidget(empty_container)
            return

        start_pos = self.rendered_items_count
        end_pos = min(start_pos + self.PAGE_SIZE, len(view_indices))

        for pos in range(start_pos, end_pos):
            index = view_indices[pos]
            item = self.current_playlist[index]
            card = self.create_playlist_item(index, item)
            self.playlist_layout.addWidget(card)

        self.rendered_items_count = end_pos

        if self.rendered_items_count < len(view_indices):
            remaining = len(view_indices) - self.rendered_items_count
            self.load_more_btn = QPushButton(f"Load More ({remaining} remaining)")
            self.load_more_btn.setObjectName("loadMoreButton")
            self.load_more_btn.setCursor(Qt.PointingHandCursor)
            self.load_more_btn.setMinimumHeight(40)
            
            self.load_more_btn.clicked.connect(self.render_playlist_batch)
            self.playlist_layout.addWidget(self.load_more_btn)

    def ensure_playlist_rendered_through(self, index):
        if not hasattr(self, "playlist_layout") or self.playlist_layout is None:
            return
        if index < 0:
            return

        view_indices = self.filtered_playlist_indices
        if view_indices is None:
            target_pos = index
            view_len = len(self.current_playlist)
        else:
            if index not in view_indices:
                return
            target_pos = view_indices.index(index)
            view_len = len(view_indices)

        while self.rendered_items_count <= target_pos and self.rendered_items_count < view_len:
            self.render_playlist_batch()

    def update_playlist_count_label(self):
        total = len(self.current_playlist)
        if self.filtered_playlist_indices is None:
            self.playlist_count_label.setText(f"{total} songs")
        else:
            visible = len(self.filtered_playlist_indices)
            self.playlist_count_label.setText(f"{visible} / {total} songs")

    def clear_playlist_widgets(self):
        while self.playlist_layout.count():
            item = self.playlist_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.rendered_items_count = 0
        if self.load_more_btn:
            self.load_more_btn = None

    def rebuild_playlist_view_indices(self):
        text = (self.playlist_filter_text or "").strip().lower()
        if not text:
            self.filtered_playlist_indices = None
            return

        indices = []
        for i, item in enumerate(self.current_playlist):
            title = str(item.get("title", "") or "").lower()
            uploader = str(item.get("uploader", "") or "").lower()
            if text in title or text in uploader:
                indices.append(i)
        self.filtered_playlist_indices = indices

    def rerender_playlist_view(self):
        self.clear_playlist_widgets()
        self.rebuild_playlist_view_indices()
        self.render_playlist_batch()
        self.update_playlist_count_label()

    def on_playlist_filter_changed(self, text):
        self.playlist_filter_text = text or ""
        self.rerender_playlist_view()

    def refresh_playlist_highlight(self):
        if not hasattr(self, "playlist_layout") or self.playlist_layout is None:
            return
        for i in range(self.playlist_layout.count()):
            item = self.playlist_layout.itemAt(i)
            w = item.widget() if item else None
            if not w or w is self.load_more_btn or w.objectName() != "playlistItem":
                continue
            idx = w.property("playlistIndex")
            try:
                idx_int = int(idx)
            except Exception:
                continue
            is_current = idx_int == self.current_index
            w.setProperty("current", is_current)
            status_label = w.findChild(QLabel, "statusIcon")
            if status_label:
                status_label.setText("▶" if (is_current and self.is_playing) else "")
            w.style().unpolish(w)
            w.style().polish(w)
            w.update()

    def load_playlist(self):
        """Load default playlist from database"""
        items = self.db.get_playlist()
        self.display_playlist(items, "Playlist")

    def show_playlist_item_menu(self, index, pos, widget):
        """Show context menu for playlist item"""
        menu = QMenu(self)
        
        play_action = menu.addAction("▶ Play")
        play_next_action = menu.addAction("⏭ Play Next")
        add_queue_action = menu.addAction("➕ Add to Queue")
        menu.addSeparator()

        open_file_action = None
        if 0 <= index < len(self.current_playlist):
            item = self.current_playlist[index]
            local_path = item.get("webpage_url")
            if isinstance(local_path, str) and local_path and os.path.exists(local_path):
                open_file_action = menu.addAction("📂 Open File Location")
                menu.addSeparator()
        
        # Check if already favorite
        is_fav = False
        if 0 <= index < len(self.current_playlist):
            item = self.current_playlist[index]
            if item.get('id'):
                is_fav = self.db.is_favorite(item['id'])
        
        fav_text = "💔 Remove Favorite" if is_fav else "⭐ Add to Favorites"
        fav_action = menu.addAction(fav_text)
        
        menu.addSeparator()
        download_action = menu.addAction("⬇ Download MP3")
        menu.addSeparator()
        remove_played_action = menu.addAction("🧹 Remove Played")
        menu.addSeparator()
        remove_action = menu.addAction("✕ Remove from Playlist")
        
        action = menu.exec_(widget.mapToGlobal(pos))
        
        if action == play_action:
            self.start_track(index)
        elif action == play_next_action:
            self.play_next_from_index(index)
        elif action == add_queue_action:
            self.add_song_to_queue(index)
        elif action == remove_action:
            self.remove_song_at_index(index)
        elif action == download_action:
            self.download_song_at_index(index)
        elif action == fav_action:
            self.toggle_favorite_at_index(index)
        elif action == remove_played_action:
            self.remove_played_tracks()
        elif open_file_action is not None and action == open_file_action:
            self.open_file_location_at_index(index)

    def open_file_location_at_index(self, index):
        if 0 <= index < len(self.current_playlist):
            item = self.current_playlist[index]
            local_path = item.get("webpage_url")
            if isinstance(local_path, str) and local_path and os.path.exists(local_path):
                folder = os.path.dirname(local_path)
                if folder and os.path.exists(folder):
                    os.startfile(folder)
                    return
        QMessageBox.information(self, "Open File Location", "File location not available for this item.")

    def play_next_from_index(self, index):
        if not (0 <= index < len(self.current_playlist)):
            return
        if self.current_index < 0:
            target = 0
        else:
            target = min(self.current_index + 1, len(self.current_playlist))
        if index == self.current_index or index == target:
            return

        current_item = self.current_playlist[self.current_index] if 0 <= self.current_index < len(self.current_playlist) else None
        moving_item = self.current_playlist.pop(index)
        if index < target:
            target -= 1
        self.current_playlist.insert(target, moving_item)

        if current_item is not None:
            self.current_index = self.current_playlist.index(current_item)

        db_ids = [it.get("db_id") for it in self.current_playlist]
        if all(db_ids):
            self.db.set_playlist_order(db_ids)

        self.rerender_playlist_view()

    def add_song_to_queue(self, index):
        """Add song at index to the end of the queue"""
        if 0 <= index < len(self.current_playlist):
            item = self.current_playlist[index].copy()
            # Generate new DB ID if needed, but for queue it's fine. 
            # If we want persistence, we should probably treat it as a new entry?
            # For now, just appending the dict is enough for runtime. 
            # If we save to DB, it might need handling.
            # Let's assume saving the list is handled by db.save_playlist which recreates entries.
            
            self.current_playlist.append(item)
            self.db.save_playlist(self.current_playlist)
            self.rerender_playlist_view()
            
            # Show small feedback
            if hasattr(self, "tray_icon") and self.tray_icon and self.tray_icon.isVisible():
                self.tray_icon.showMessage("Added to Queue", f"{item['title']} added to end of playlist.", QSystemTrayIcon.Information, 2000)

    def remove_played_tracks(self):
        if self.current_index <= 0:
            return

        played = self.current_playlist[:self.current_index]
        remaining = self.current_playlist[self.current_index:]

        for item in played:
            db_id = item.get("db_id")
            if db_id:
                self.db.remove_from_playlist(db_id)

        self.current_playlist = remaining
        self.current_index = 0 if self.current_playlist else -1

        db_ids = [it.get("db_id") for it in self.current_playlist]
        if all(db_ids):
            self.db.set_playlist_order(db_ids)

        self.rerender_playlist_view()

    def toggle_favorite_at_index(self, index):
        """Toggle favorite status"""
        if 0 <= index < len(self.current_playlist):
            item = self.current_playlist[index]
            if self.db.is_favorite(item['id']):
                self.db.remove_favorite(item['id'])
                QMessageBox.information(self, "Favorites", "Removed from favorites")
            else:
                self.db.add_favorite(item)
                QMessageBox.information(self, "Favorites", "Added to favorites")

    def remove_song_at_index(self, index):
        """Remove song from playlist"""
        if 0 <= index < len(self.current_playlist):
            item_db_id = self.current_playlist[index].get('db_id')
            if item_db_id:
                self.db.remove_from_playlist(item_db_id)
            
            if index < self.current_index:
                self.current_index -= 1
            elif index == self.current_index:
                self.stop_media()
                self.current_index = -1
            
            # Reload based on current view context? 
            # Simpler to just remove from UI and list for now
            self.current_playlist.pop(index)
            self.rerender_playlist_view()

    def download_song_at_index(self, index):
        """Download song as MP3"""
        if 0 <= index < len(self.current_playlist):
            item = self.current_playlist[index]
            
            # Use configured path or ask
            folder = self.config.get("download_path")
            if not folder or not os.path.exists(folder):
                folder = QFileDialog.getExistingDirectory(self, "Select Download Folder")
            
            if not folder:
                return
            
            self.set_now_playing_title(f"Downloading: {item['title'][:30]}...")
            
            self.dl_worker = DownloadWorker(item['webpage_url'], folder)
            self.dl_worker.finished.connect(lambda: self.on_download_complete())
            self.dl_worker.error.connect(lambda e: self.on_download_error(e))
            self.dl_worker.start()

    def on_download_complete(self):
        """Handle download completion"""
        QMessageBox.information(self, "Success", "Download completed!")
        if self.current_index >= 0:
            self.set_now_playing_title(self.current_playlist[self.current_index]['title'])
        else:
            self.set_now_playing_title("Ready to Play")

    def on_download_error(self, error):
        """Handle download error"""
        QMessageBox.critical(self, "Error", f"Download failed: {error}")

    def clear_all_playlist(self):
        """Clear entire playlist"""
        reply = QMessageBox.question(
            self, 'Clear Playlist',
            "Are you sure you want to clear all songs?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.stop_media()
            self.db.clear_playlist()
            self.current_playlist = []
            self.current_index = -1
            self.display_playlist([], "Playlist")
            self.set_now_playing_title("Playlist Cleared")
            self.uploader_label.setText("Add songs to get started")
            self.album_art_label.setText("♪")

    # ==================== PLAYBACK CONTROL ====================
    
    def add_link(self):
        """Add YouTube link or search query"""
        query = self.url_input.text().strip()
        if not query:
            return
        
        self.add_btn.setEnabled(False)
        self.add_btn.setText("Loading...")
        
        self.worker = YouTubeWorker(query)
        self.worker.finished.connect(self.on_link_added)
        self.worker.error.connect(self.on_link_error)
        self.worker.start()

    def on_link_added(self, results):
        """Handle successful link addition"""
        self.add_btn.setEnabled(True)
        self.add_btn.setText("Add")
        self.url_input.clear()
        
        count = 0
        for info in results:
            if info:
                self.db.add_to_playlist(info)
                count += 1
        
        self.load_playlist()
        
        # Show notification
        self.set_now_playing_title(f"✓ Added {count} song(s)")
        QTimer.singleShot(3000, lambda: self.set_now_playing_title("Ready to Play") if not self.is_playing else None)

    def on_link_error(self, error):
        """Handle link addition error"""
        self.add_btn.setEnabled(True)
        self.add_btn.setText("Add")
        QMessageBox.warning(self, "Error", f"Failed to add: {error}")

    def start_track(self, index):
        """Start playing track at index"""
        if 0 <= index < len(self.current_playlist):
            # Stop any existing stream worker
            if hasattr(self, 'stream_worker') and self.stream_worker and self.stream_worker.isRunning():
                self.stream_worker.quit()
                self.stream_worker.wait()

            self.current_index = index
            self.is_loading_stream = True
            item = self.current_playlist[index]
            self.current_track_title = item.get('title', '') or ''
            
            # Set temporary loading state
            self.is_playing = False 
            self.set_now_playing_title(f"Loading: {item['title'][:40]}...")
            self.ensure_playlist_rendered_through(index)
            self.refresh_playlist_highlight()
            
            # Check if local file
            if os.path.exists(item['webpage_url']):
                self.on_stream_ready(item['id'], item['webpage_url'])
            else:
                # Fetch stream URL
                self.stream_worker = StreamUrlWorker(item['webpage_url'], item['id'])
                self.stream_worker.finished.connect(self.on_stream_ready)
                self.stream_worker.error.connect(self.on_stream_error)
                self.stream_worker.start()

    def on_stream_ready(self, video_id, stream_url):
        """Handle stream URL ready"""
        if self.current_index >= 0:
            item = self.current_playlist[self.current_index]
            if item['id'] == video_id:
                self.is_loading_stream = False
                self.current_track_title = item.get('title', '') or ''
                self.player.play_media(stream_url)
                self.player.set_rate(self.playback_rate)
                
                self.set_now_playing_title(item['title'])
                self.uploader_label.setText(item['uploader'])
                
                self.play_btn.setText("⏸")
                self.btn_play_big.setText("⏸")
                self.is_playing = True
                self.refresh_playlist_highlight()
                
                # Start rotation
                self.rotation_timer.start()
                if hasattr(self, "eq_visualizer") and self.eq_visualizer:
                    self.eq_visualizer.set_playing(True)
                if not self.glow_timer.isActive():
                    self.glow_timer.start()
                
                # Load thumbnail
                self.load_thumbnail(item.get('thumbnail'))
                
                # Add to history
                self.db.add_to_history(item)

    def on_stream_error(self, error):
        """Handle stream error"""
        self.set_now_playing_title(f"Error: {error}")
        print(f"Stream error: {error}")
        self.is_loading_stream = False
        
        # Try next song automatically after delay
        if self.current_index < len(self.current_playlist) - 1:
            QTimer.singleShot(2000, self.play_next)
        else:
            QMessageBox.warning(self, "Playback Error", f"Cannot play: {error}")

    def load_thumbnail(self, url):
        """Load and display thumbnail"""
        title = self.current_track_title or self.info_label.text() or ""
        center_pixmap = None

        try:
            if url:
                pixmap = QPixmap()
                if os.path.exists(url):
                    pixmap.load(url)
                else:
                    response = requests.get(url, timeout=5)
                    pixmap.loadFromData(response.content)
                if not pixmap.isNull():
                    center_pixmap = pixmap
        except:
            center_pixmap = None

        # Set Dynamic Background
        self.set_dynamic_background(center_pixmap)

        vinyl = self.build_vinyl_pixmap(title, center_pixmap)
        self.original_album_pixmap = vinyl
        self.album_art_label.setText("")
        self.album_art_label.setPixmap(vinyl)
        self.fade_in_album_art()

    def build_vinyl_pixmap(self, title, center_pixmap=None):
        size = 320
        pm = QPixmap(size, size)
        pm.fill(Qt.transparent)

        painter = QPainter(pm)
        painter.setRenderHint(QPainter.Antialiasing)

        center = QPointF(size / 2, size / 2)
        outer_radius = size / 2

        vinyl_grad = QRadialGradient(center, outer_radius)
        vinyl_grad.setColorAt(0.0, QColor(20, 20, 20))
        vinyl_grad.setColorAt(0.65, QColor(5, 5, 5))
        vinyl_grad.setColorAt(1.0, QColor(0, 0, 0))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(vinyl_grad))
        painter.drawEllipse(QRectF(0, 0, size, size))

        groove_pen = QPen(QColor(255, 255, 255, 14))
        groove_pen.setWidth(1)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(groove_pen)
        for r in range(38, int(outer_radius) - 6, 7):
            painter.drawEllipse(center, r, r)

        glare_pen = QPen(QColor(255, 255, 255, 26))
        glare_pen.setWidth(7)
        glare_pen.setCapStyle(Qt.RoundCap)
        painter.setPen(glare_pen)
        painter.drawArc(QRectF(18, 18, size - 36, size - 36), 40 * 16, 70 * 16)

        themes = {
            'purple': '#7b2ff7',
            'blue': '#00fff5',
            'orange': '#ff00ff',
            'green': '#00b894',
            'neon': '#00fff5'
        }
        accent = themes.get(self.current_theme, '#7b2ff7')
        accent_l = self.lighten_color(accent, 18)
        accent_d = self.darken_color(accent, 18)

        label_radius = 72
        label_rect = QRectF(center.x() - label_radius, center.y() - label_radius, label_radius * 2, label_radius * 2)
        label_grad = QRadialGradient(center, label_radius)
        label_grad.setColorAt(0.0, QColor(accent_l))
        label_grad.setColorAt(1.0, QColor(accent_d))
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(label_grad))
        painter.drawEllipse(label_rect)

        if center_pixmap and not center_pixmap.isNull():
            inner_size = int(label_radius * 2 - 18)
            scaled = center_pixmap.scaled(inner_size, inner_size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            clip = QPainterPath()
            clip.addEllipse(QRectF(center.x() - inner_size / 2, center.y() - inner_size / 2, inner_size, inner_size))
            painter.save()
            painter.setClipPath(clip)
            painter.drawPixmap(int(center.x() - scaled.width() / 2), int(center.y() - scaled.height() / 2), scaled)
            painter.restore()
        else:
            painter.setPen(QPen(QColor(255, 255, 255, 90)))
            painter.setFont(QFont("Segoe UI", 26, QFont.Bold))
            painter.drawText(label_rect, Qt.AlignCenter, "♪")

        mode = self.config.get("theme_mode", "dark")
        self._draw_label_title(painter, title, label_rect, mode)

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 210))
        painter.drawEllipse(center, 7, 7)
        painter.setBrush(QColor(220, 220, 220, 180))
        painter.drawEllipse(center, 2, 2)

        painter.end()
        return pm

    def _draw_label_title(self, painter, title, label_rect, mode):
        text = (title or "").strip()
        if not text:
            return
        text = " ".join(text.split())

        painter.save()
        max_width = max(int(label_rect.width() - 18), 10)
        max_height = max(int(label_rect.height() - 18), 10)
        color = QColor(0, 0, 0, 235) if mode == "light" else QColor(255, 255, 255, 245)
        outline = QColor(255, 255, 255, 235) if mode == "light" else QColor(0, 0, 0, 220)

        font_sizes = [13, 12, 11, 10, 9, 8]
        chosen_font = QFont("Segoe UI", 10, QFont.Bold)
        chosen_lines = None

        def split_two_lines(s, metrics_):
            words = s.split(" ")
            if not words:
                return ["", ""]
            line1 = ""
            idx = 0
            while idx < len(words):
                candidate = words[idx] if not line1 else f"{line1} {words[idx]}"
                if metrics_.horizontalAdvance(candidate) <= max_width:
                    line1 = candidate
                    idx += 1
                    continue
                break
            if not line1:
                line1 = metrics_.elidedText(words[0], Qt.ElideRight, max_width)
                idx = 1
            rest = " ".join(words[idx:]).strip()
            line2 = metrics_.elidedText(rest, Qt.ElideRight, max_width) if rest else ""
            return [line1, line2]

        for size in font_sizes:
            f = QFont("Segoe UI", size, QFont.Bold)
            painter.setFont(f)
            m = painter.fontMetrics()
            lines = split_two_lines(text, m)
            h = m.height()
            used_h = h * (2 if lines[1] else 1)
            if used_h <= max_height:
                chosen_font = f
                chosen_lines = lines
                break

        painter.setFont(chosen_font)
        m = painter.fontMetrics()
        lines = chosen_lines or split_two_lines(text, m)
        h = m.height()
        line_count = 2 if lines[1] else 1
        total_h = h * line_count
        start_y = int(label_rect.center().y() - total_h / 2 + m.ascent())

        for i in range(line_count):
            line = lines[i]
            if not line:
                continue
            w = m.horizontalAdvance(line)
            x = int(label_rect.center().x() - w / 2)
            y = start_y + i * h
            painter.setPen(outline)
            painter.drawText(x - 1, y, line)
            painter.drawText(x + 1, y, line)
            painter.drawText(x, y - 1, line)
            painter.drawText(x, y + 1, line)
            painter.drawText(x - 1, y - 1, line)
            painter.drawText(x + 1, y + 1, line)
            painter.setPen(color)
            painter.drawText(x, y, line)

        painter.restore()

    def toggle_play(self):
        """Toggle play/pause"""
        if self.current_index == -1 and self.current_playlist:
            self.start_track(0)
            return
        
        is_playing = self.player.toggle_play()
        
        icon = "⏸" if is_playing else "▶"
        self.play_btn.setText(icon)
        self.btn_play_big.setText(icon)
        self.is_playing = is_playing
        self.refresh_playlist_highlight()
        
        if is_playing:
            self.rotation_timer.start()
            if hasattr(self, "eq_visualizer") and self.eq_visualizer:
                self.eq_visualizer.set_playing(True)
            if not self.glow_timer.isActive():
                self.glow_timer.start()
        else:
            self.rotation_timer.stop()
            if hasattr(self, "eq_visualizer") and self.eq_visualizer:
                self.eq_visualizer.set_playing(False)
            self.glow_timer.stop()

    def stop_media(self):
        """Stop playback"""
        self.player.stop()
        self.play_btn.setText("▶")
        self.btn_play_big.setText("▶")
        self.is_playing = False
        self.refresh_playlist_highlight()
        self.seek_slider.setValue(0)
        self.current_time_label.setText("0:00")
        self.rotation_timer.stop()
        if hasattr(self, "eq_visualizer") and self.eq_visualizer:
            self.eq_visualizer.set_playing(False)
        self.glow_timer.stop()

    def play_next(self):
        """Play next track"""
        if not self.current_playlist:
            return
        
        if self.repeat_mode == 2:  # Repeat One
            self.start_track(self.current_index)
            return
        
        if self.shuffle_mode:
            next_idx = random.randint(0, len(self.current_playlist) - 1)
        else:
            next_idx = self.current_index + 1
            if next_idx >= len(self.current_playlist):
                if self.repeat_mode == 1:  # Repeat All
                    next_idx = 0
                else:
                    return
        
        self.start_track(next_idx)

    def play_prev(self):
        """Play previous track"""
        if not self.current_playlist:
            return
        
        # If played > 3 seconds, restart current
        if self.player.get_time() > 3000:
            self.player.set_position(0)
            return
        
        if self.shuffle_mode:
            prev_idx = random.randint(0, len(self.current_playlist) - 1)
        else:
            prev_idx = self.current_index - 1
            if prev_idx < 0:
                prev_idx = len(self.current_playlist) - 1
        
        self.start_track(prev_idx)

    def toggle_repeat(self):
        """Toggle repeat mode"""
        self.repeat_mode = (self.repeat_mode + 1) % 3
        modes = ["Off", "All", "One"]
        icons = ["⟲", "🔁", "🔂"]
        self.repeat_btn.setText(f"{icons[self.repeat_mode]}")
        self.repeat_btn.setToolTip(f"Repeat: {modes[self.repeat_mode]}")
        self.repeat_btn.setProperty("toggled", self.repeat_mode != 0)
        self.repeat_btn.style().unpolish(self.repeat_btn)
        self.repeat_btn.style().polish(self.repeat_btn)
        self.repeat_btn.update()

    def toggle_shuffle(self):
        """Toggle shuffle mode"""
        self.shuffle_mode = not self.shuffle_mode
        self.shuffle_btn.setText("🔀")
        self.shuffle_btn.setToolTip(f"Shuffle: {'On' if self.shuffle_mode else 'Off'}")
        self.shuffle_btn.setProperty("toggled", self.shuffle_mode)
        self.shuffle_btn.style().unpolish(self.shuffle_btn)
        self.shuffle_btn.style().polish(self.shuffle_btn)
        self.shuffle_btn.update()

    def change_volume(self, value):
        """Change volume"""
        self.player.set_volume(value)

    def save_volume_setting(self):
        if hasattr(self, "volume_slider") and self.volume_slider is not None:
            self.config.set("volume", int(self.volume_slider.value()))

    def change_speed(self, index):
        """Change playback speed"""
        speeds = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]
        if 0 <= index < len(speeds):
            self.playback_rate = speeds[index]
            self.player.set_rate(self.playback_rate)

    def change_eq(self, index):
        """Change equalizer preset"""
        if index <= 0:
            self.player.disable_eq()
        else:
            self.player.set_eq_preset(index - 1)

    def slider_pressed(self):
        """Handle seek slider press"""
        self.is_dragging_slider = True

    def slider_released(self):
        """Handle seek slider release"""
        val = self.seek_slider.value()
        pos = val / 1000.0
        self.player.set_position(pos)
        self.is_dragging_slider = False

    def update_seek_buttons_tooltips(self):
        if hasattr(self, "seek_back_btn") and self.seek_back_btn is not None:
            self.seek_back_btn.setToolTip(f"Back {self.seek_step_sec}s")
        if hasattr(self, "seek_forward_btn") and self.seek_forward_btn is not None:
            self.seek_forward_btn.setToolTip(f"Forward {self.seek_step_sec}s")

    def seek_relative_seconds(self, delta_seconds):
        try:
            delta_ms = int(float(delta_seconds) * 1000)
        except Exception:
            return
        self.player.seek_relative(delta_ms)
        self.update_ui()

    def update_ui(self):
        """Update UI elements (called every second)"""
        state = self.player.get_state()
        state_val = state.value if hasattr(state, 'value') else state

        length = self.player.get_length()
        current = self.player.get_time()

        if not self.is_loading_stream:
            if self.player.has_ended() or (length > 0 and current >= max(0, length - 400)):
                if self.current_index >= 0 and self.current_playlist:
                    self.play_next()
                return

        if hasattr(self, "playback_status_label") and self.playback_status_label is not None:
            if state_val in [1, 2]:
                self._buffering_phase = (self._buffering_phase + 1) % 4
                dots = "." * self._buffering_phase
                self.playback_status_label.setText(f"Buffering{dots}")
            elif state_val == 3:
                self.playback_status_label.setText("Playing")
            elif state_val == 4:
                self.playback_status_label.setText("Paused")
            elif state_val == 5:
                self.playback_status_label.setText("Stopped")
            elif state_val == 7:
                self.playback_status_label.setText("Error")
            else:
                self.playback_status_label.setText("Ready")

        if length > 0:
            self.total_time_label.setText(self.format_duration(length // 1000))
            self.current_time_label.setText(self.format_duration(max(0, current) // 1000))
            if not self.is_dragging_slider:
                pos = self.player.get_position()
                self.seek_slider.setValue(int(pos * 1000))

    # ==================== SHORTCUTS ====================
    
    def setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        # Space: Play/Pause
        QShortcut(QKeySequence(Qt.Key_Space), self, self.toggle_play)

        QShortcut(QKeySequence(Qt.Key_K), self, self.toggle_play)
        QShortcut(QKeySequence(Qt.Key_J), self, lambda: self.seek_relative_seconds(-self.seek_step_sec))
        QShortcut(QKeySequence(Qt.Key_L), self, lambda: self.seek_relative_seconds(self.seek_step_sec))
        QShortcut(QKeySequence(Qt.ALT + Qt.Key_Left), self, lambda: self.seek_relative_seconds(-self.seek_step_sec))
        QShortcut(QKeySequence(Qt.ALT + Qt.Key_Right), self, lambda: self.seek_relative_seconds(self.seek_step_sec))
        
        # Arrow Up/Down: Volume
        QShortcut(QKeySequence(Qt.Key_Up), self, 
                 lambda: self.volume_slider.setValue(min(100, self.volume_slider.value() + 5)))
        QShortcut(QKeySequence(Qt.Key_Down), self, 
                 lambda: self.volume_slider.setValue(max(0, self.volume_slider.value() - 5)))
        
        # Ctrl + Arrow: Next/Prev
        QShortcut(QKeySequence(Qt.CTRL + Qt.Key_Right), self, self.play_next)
        QShortcut(QKeySequence(Qt.CTRL + Qt.Key_Left), self, self.play_prev)
        
        # Ctrl+L: Focus search
        QShortcut(QKeySequence("Ctrl+L"), self, self.focus_search)

    # ==================== NAVIGATION HANDLERS ====================
    
    def toggle_sidebar(self):
        """Toggle sidebar collapse"""
        # Animation for sidebar width
        current_width = self.sidebar.width()
        target_width = 70 if current_width > 100 else 240
        
        self.sidebar.setFixedWidth(target_width)
        self.collapse_btn.setText("▶" if target_width == 70 else "◀")

    def show_home(self):
        """Show home view (current playlist)"""
        self.load_playlist()

    def focus_search(self):
        """Focus on search input"""
        self.url_input.setFocus()
        self.url_input.selectAll()

    def search_by_current_artist(self):
        if not hasattr(self, "uploader_label") or self.uploader_label is None:
            return
        artist = (self.uploader_label.text() or "").strip()
        if not artist or artist in ["Select a song from playlist", "Add songs to get started"]:
            return
        self.url_input.setText(artist)
        self.focus_search()

    def show_local_files(self):
        """Show local file selection dialog"""
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Audio Files", "", "Audio Files (*.mp3 *.wav *.ogg *.m4a)"
        )
        if files:
            local_items = []
            for f in files:
                item = {
                    'id': f, 
                    'title': os.path.basename(f),
                    'webpage_url': f, 
                    'uploader': 'Local File',
                    'duration': 0, 
                    'thumbnail': None,
                    'db_id': None 
                }
                local_items.append(item)
            
            self.display_playlist(local_items, "Local Files")
            if local_items:
                self.start_track(0)

    def show_favorites(self):
        """Show favorites"""
        favorites = self.db.get_favorites()
        if favorites:
            self.display_playlist(favorites, "Favorites")
        else:
            QMessageBox.information(self, "Favorites", "No favorites yet. Add some songs!")

    def show_history(self):
        """Show listening history"""
        history = self.db.get_history(limit=50)
        if history:
            self.display_playlist(history, "History")
        else:
            QMessageBox.information(self, "History", "No history yet!")

    def show_downloads(self):
        """Show downloaded files"""
        folder = self.config.get("download_path")
        
        # Create folder if not exists
        if folder and not os.path.exists(folder):
            try:
                os.makedirs(folder)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not create download folder: {e}")
                return

        if not folder or not os.path.exists(folder):
            QMessageBox.information(self, "Downloads", "Please set a valid download folder in Settings.")
            return

        files = [f for f in os.listdir(folder) if f.endswith(('.mp3', '.wav', '.ogg', '.m4a'))]
        
        if not files:
            QMessageBox.information(self, "Downloads", "No downloaded songs found.")
            return

        download_items = []
        for f in files:
            full_path = os.path.join(folder, f)
            item = {
                'id': full_path,
                'title': os.path.splitext(f)[0],
                'webpage_url': full_path,
                'uploader': 'Downloaded',
                'duration': 0,
                'thumbnail': None,
                'db_id': None
            }
            download_items.append(item)
        
        self.display_playlist(download_items, "Downloads")
        if download_items:
            self.start_track(0)

    def show_settings(self):
        """Show settings dialog"""
        dialog = SettingsDialog(self.config, self)

        old_theme = self.current_theme
        old_mode = self.config.get("theme_mode", "dark")
        old_seek_step = int(self.config.get("seek_step_sec", 10) or 10)

        def preview():
            theme = dialog.theme_combo.currentText()
            mode = dialog.mode_combo.currentText()
            self.current_theme = theme
            self.config.config["theme_mode"] = mode
            try:
                self.auto_accent = bool(dialog.auto_accent_cb.isChecked())
                self.auto_mode = bool(dialog.auto_mode_cb.isChecked())
            except Exception:
                pass
            self.apply_modern_theme()

        dialog.theme_combo.currentIndexChanged.connect(lambda _i: preview())
        dialog.mode_combo.currentIndexChanged.connect(lambda _i: preview())
        try:
            dialog.auto_accent_cb.toggled.connect(lambda checked: preview())
            dialog.auto_mode_cb.toggled.connect(lambda checked: preview())
        except Exception:
            pass

        result = dialog.exec_()

        if result == QDialog.Accepted:
            new_theme = self.config.get("theme", "purple")
            new_mode = self.config.get("theme_mode", "dark")
            new_seek_step = int(self.config.get("seek_step_sec", 10) or 10)

            self.current_theme = new_theme
            self.config.config["theme_mode"] = new_mode
            self.seek_step_sec = new_seek_step
            self.update_seek_buttons_tooltips()
            self.auto_accent = bool(self.config.get("auto_accent", True))
            self.auto_mode = bool(self.config.get("auto_mode", True))
            try:
                aout = self.config.get("audio_output", "")
                dev = self.config.get("audio_device_id", "")
                if aout or dev:
                    self.player.set_audio_output_device(aout, dev)
            except Exception:
                pass
            self.apply_modern_theme()

            theme_map = {"purple": 0, "blue": 1, "orange": 2, "green": 3}
            self.theme_combo.blockSignals(True)
            try:
                self.theme_combo.setCurrentIndex(theme_map.get(new_theme, 0))
            finally:
                self.theme_combo.blockSignals(False)
        else:
            self.current_theme = old_theme
            self.config.config["theme_mode"] = old_mode
            self.config.config["seek_step_sec"] = old_seek_step
            self.seek_step_sec = old_seek_step
            self.update_seek_buttons_tooltips()
            # Restore auto flags from config in case dialog toggles were canceled
            self.auto_accent = bool(self.config.get("auto_accent", True))
            self.auto_mode = bool(self.config.get("auto_mode", True))
            self.apply_modern_theme()

    # ==================== CLEANUP ====================
    
    def closeEvent(self, event):
        """Clean up on close"""
        self.stop_media()
        
        # Stop workers
        for worker_name in ['worker', 'stream_worker', 'dl_worker']:
            if hasattr(self, worker_name):
                worker = getattr(self, worker_name)
                if worker and worker.isRunning():
                    worker.quit()
                    worker.wait()
        
        event.accept()
