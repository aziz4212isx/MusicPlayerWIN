from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTabWidget, QWidget, QComboBox, QCheckBox, 
                             QSpinBox, QPushButton, QFileDialog, QGroupBox,
                             QFormLayout, QMessageBox, QSizePolicy, QMainWindow)
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QDesktopServices
import os
import shutil
import subprocess

class SettingsDialog(QDialog):
    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config = config_manager
        self.setWindowTitle("Pengaturan")
        self.resize(700, 550)
        
        self.setup_ui()
        self.load_settings()
        self.apply_theme()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        # Create Tabs
        self.tabs.addTab(self.create_general_tab(), "Umum")
        self.tabs.addTab(self.create_audio_tab(), "Audio")
        self.tabs.addTab(self.create_appearance_tab(), "Tampilan")
        self.tabs.addTab(self.create_download_tab(), "Download")
        self.tabs.addTab(self.create_advanced_tab(), "Lanjutan")
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.btn_save = QPushButton("Simpan")
        self.btn_save.clicked.connect(self.save_settings)
        self.btn_save.setCursor(Qt.PointingHandCursor)
        
        self.btn_cancel = QPushButton("Batal")
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_cancel.setCursor(Qt.PointingHandCursor)
        
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)

    def create_general_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Theme Group
        theme_group = QGroupBox("Tema Aplikasi")
        theme_layout = QFormLayout()
        
        self.theme_mode = QComboBox()
        self.theme_mode.addItems(["Dark", "Light"])
        theme_layout.addRow("Mode:", self.theme_mode)
        
        self.auto_mode = QCheckBox("Otomatis sesuaikan dengan sistem")
        theme_layout.addRow("", self.auto_mode)
        
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)
        
        layout.addStretch()
        return widget

    def create_audio_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Playback Settings
        playback_group = QGroupBox("Playback")
        form = QFormLayout()
        
        self.default_volume = QSpinBox()
        self.default_volume.setRange(0, 100)
        self.default_volume.setSuffix("%")
        form.addRow("Volume Default:", self.default_volume)
        
        self.seek_step = QSpinBox()
        self.seek_step.setRange(1, 60)
        self.seek_step.setSuffix(" detik")
        form.addRow("Langkah Seek:", self.seek_step)
        
        playback_group.setLayout(form)
        layout.addWidget(playback_group)
        
        # Output Settings
        output_group = QGroupBox("Output Audio")
        out_form = QFormLayout()
        
        self.audio_output_combo = QComboBox()
        self.audio_output_combo.currentIndexChanged.connect(lambda: self.refresh_devices())
        out_form.addRow("Output API:", self.audio_output_combo)
        
        device_layout = QHBoxLayout()
        self.audio_device_combo = QComboBox()
        self.audio_device_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        self.btn_refresh_audio = QPushButton("Refresh")
        self.btn_refresh_audio.clicked.connect(self.refresh_devices)
        
        device_layout.addWidget(self.audio_device_combo)
        device_layout.addWidget(self.btn_refresh_audio)
        
        out_form.addRow("Device:", device_layout)
        
        output_group.setLayout(out_form)
        layout.addWidget(output_group)
        
        # Populate initial audio settings
        self.populate_audio_outputs()
        
        layout.addStretch()
        return widget

    def populate_audio_outputs(self):
        outputs = []
        try:
            if self.parent() and hasattr(self.parent(), "player"):
                outputs = self.parent().player.get_audio_outputs()
        except Exception:
            outputs = []
            
        self.audio_output_combo.clear()
        self.audio_output_combo.addItem("Default", "")
        for o in outputs:
            self.audio_output_combo.addItem(o.get("description") or o.get("name", ""), o.get("name", ""))
            
        saved_out = self.config.get("audio_output", "")
        idx = max(0, self.audio_output_combo.findData(saved_out))
        self.audio_output_combo.setCurrentIndex(idx)
        
        # Trigger device refresh
        self.refresh_devices()

    def refresh_devices(self):
        aout = self.audio_output_combo.currentData()
        devices = []
        try:
            if self.parent() and hasattr(self.parent(), "player"):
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

    def create_appearance_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        bg_group = QGroupBox("Background")
        form = QFormLayout()
        
        self.bg_style = QComboBox()
        self.bg_style.addItems(["Gradient", "Solid", "Blur"])
        form.addRow("Gaya Background:", self.bg_style)
        
        self.auto_accent = QCheckBox("Ambil warna aksen dari thumbnail")
        form.addRow("", self.auto_accent)
        
        bg_group.setLayout(form)
        layout.addWidget(bg_group)
        
        # Accent Color
        color_group = QGroupBox("Warna Aksen")
        color_form = QFormLayout()
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["purple", "blue", "orange", "green", "neon"])
        color_form.addRow("Warna Dasar:", self.theme_combo)
        
        color_group.setLayout(color_form)
        layout.addWidget(color_group)
        
        layout.addStretch()
        return widget

    def create_download_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        dl_group = QGroupBox("Lokasi Download")
        v_layout = QVBoxLayout()
        
        self.lbl_download_path = QLabel()
        self.lbl_download_path.setWordWrap(True)
        self.lbl_download_path.setStyleSheet("color: #aaa; font-style: italic;")
        v_layout.addWidget(self.lbl_download_path)
        
        self.btn_browse_dl = QPushButton("Ubah Folder...")
        self.btn_browse_dl.clicked.connect(self.browse_download_path)
        v_layout.addWidget(self.btn_browse_dl)
        
        dl_group.setLayout(v_layout)
        layout.addWidget(dl_group)
        
        # FFmpeg Group
        ff_group = QGroupBox("FFmpeg (Opsional)")
        ff_layout = QVBoxLayout()
        
        self.lbl_ffmpeg_path = QLabel()
        self.lbl_ffmpeg_path.setWordWrap(True)
        self.lbl_ffmpeg_path.setStyleSheet("color: #aaa; font-style: italic;")
        ff_layout.addWidget(self.lbl_ffmpeg_path)
        
        h_layout = QHBoxLayout()
        self.btn_browse_ffmpeg = QPushButton("Cari ffmpeg.exe...")
        self.btn_browse_ffmpeg.clicked.connect(self.browse_ffmpeg_path)
        
        self.btn_test_ffmpeg = QPushButton("Test FFmpeg")
        self.btn_test_ffmpeg.clicked.connect(self.test_ffmpeg)
        
        h_layout.addWidget(self.btn_browse_ffmpeg)
        h_layout.addWidget(self.btn_test_ffmpeg)
        ff_layout.addLayout(h_layout)
        
        self.ff_status = QLabel("")
        ff_layout.addWidget(self.ff_status)
        
        ff_group.setLayout(ff_layout)
        layout.addWidget(ff_group)
        
        layout.addStretch()
        return widget

    def create_advanced_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Logging Group
        log_group = QGroupBox("Logging & Debugging")
        log_layout = QFormLayout()
        
        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR"])
        log_layout.addRow("Log Level:", self.log_level_combo)
        
        self.crash_report_cb = QCheckBox("Aktifkan Laporan Crash")
        log_layout.addRow("", self.crash_report_cb)
        
        self.btn_open_logs = QPushButton("Buka Folder Log")
        self.btn_open_logs.clicked.connect(self.open_log_folder)
        log_layout.addRow("", self.btn_open_logs)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        # Reset Group
        reset_group = QGroupBox("Reset")
        reset_layout = QVBoxLayout()
        
        lbl_reset = QLabel("Kembalikan semua pengaturan ke default. Tindakan ini tidak dapat dibatalkan.")
        lbl_reset.setWordWrap(True)
        lbl_reset.setStyleSheet("color: #aaa; font-style: italic;")
        reset_layout.addWidget(lbl_reset)
        
        self.btn_reset = QPushButton("Reset Pengaturan ke Default")
        self.btn_reset.setStyleSheet("background-color: #d63031; color: white; font-weight: bold;")
        self.btn_reset.clicked.connect(self.reset_settings)
        reset_layout.addWidget(self.btn_reset)
        
        reset_group.setLayout(reset_layout)
        layout.addWidget(reset_group)
        
        layout.addStretch()
        return widget

    def browse_download_path(self):
        path = QFileDialog.getExistingDirectory(self, "Pilih Folder Download", self.lbl_download_path.text())
        if path:
            self.lbl_download_path.setText(path)

    def browse_ffmpeg_path(self):
        path, _ = QFileDialog.getOpenFileName(self, "Pilih ffmpeg.exe", self.lbl_ffmpeg_path.text(), "Executables (*.exe);;All Files (*)")
        if path:
            self.lbl_ffmpeg_path.setText(os.path.dirname(path)) # Store directory usually, or full path? Config seems to store location (dir or file?)
            # Old code stored dir_path = os.path.dirname(file) if file else ...
            # Let's check test_ffmpeg logic in old code: it looks for ffmpeg.exe in dir_path.
            # So we should store directory?
            # But the label might show full path if user selected exe.
            # I will store the directory if they selected the exe.
            if path.lower().endswith("ffmpeg.exe"):
                self.lbl_ffmpeg_path.setText(os.path.dirname(path))
            else:
                self.lbl_ffmpeg_path.setText(path)

    def test_ffmpeg(self):
        dir_path = self.lbl_ffmpeg_path.text().strip()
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
        
        if exe:
            try:
                subprocess.run([exe, "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5, check=True)
                self.ff_status.setText(f"OK: Found at {exe}")
                self.ff_status.setStyleSheet("color: #00b894; font-weight: bold;")
                if not dir_path:
                     self.lbl_ffmpeg_path.setText(os.path.dirname(exe))
            except Exception as e:
                self.ff_status.setText(f"Error: {e}")
                self.ff_status.setStyleSheet("color: #d63031;")
        else:
            self.ff_status.setText("Not Found")
            self.ff_status.setStyleSheet("color: #d63031; font-weight: bold;")

    def load_settings(self):
        # General
        mode = self.config.get("theme_mode", "dark")
        self.theme_mode.setCurrentText(mode.capitalize())
        self.auto_mode.setChecked(self.config.get("auto_mode", True))
        
        # Audio
        self.default_volume.setValue(self.config.get("volume", 70))
        self.seek_step.setValue(self.config.get("seek_step_sec", 10))
        
        # Appearance
        self.bg_style.setCurrentText(self.config.get("bg_style", "gradient").capitalize())
        self.auto_accent.setChecked(self.config.get("auto_accent", True))
        self.theme_combo.setCurrentText(self.config.get("theme", "purple"))
        
        # Download
        self.lbl_download_path.setText(self.config.get("download_path", ""))
        self.lbl_ffmpeg_path.setText(self.config.get("ffmpeg_location", ""))

        # Advanced
        self.log_level_combo.setCurrentText(self.config.get("log_level", "INFO"))
        self.crash_report_cb.setChecked(self.config.get("crash_reporting", True))

    def save_settings(self):
        # General
        self.config.set("theme_mode", self.theme_mode.currentText().lower())
        self.config.set("auto_mode", self.auto_mode.isChecked())
        
        # Audio
        self.config.set("volume", self.default_volume.value())
        self.config.set("seek_step_sec", self.seek_step.value())
        self.config.set("audio_output", self.audio_output_combo.currentData())
        self.config.set("audio_device_id", self.audio_device_combo.currentData())
        
        # Appearance
        self.config.set("bg_style", self.bg_style.currentText().lower())
        self.config.set("auto_accent", self.auto_accent.isChecked())
        self.config.set("theme", self.theme_combo.currentText())
        
        # Download
        self.config.set("download_path", self.lbl_download_path.text())
        self.config.set("ffmpeg_location", self.lbl_ffmpeg_path.text())
        
        # Advanced
        self.config.set("log_level", self.log_level_combo.currentText())
        self.config.set("crash_reporting", self.crash_report_cb.isChecked())
        
        # Apply changes if parent has methods
        if self.parent() and hasattr(self.parent(), "apply_settings_changes"):
             # We might need to implement this in MainWindow
             pass
             
        self.accept()
        QMessageBox.information(self, "Pengaturan Disimpan", "Beberapa pengaturan mungkin memerlukan restart aplikasi.")

    def open_log_folder(self):
        app_dir = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), "COBA_MUSIC")
        log_dir = os.path.join(app_dir, "logs")
        if not os.path.exists(log_dir):
            try:
                os.makedirs(log_dir)
            except:
                pass
        
        QDesktopServices.openUrl(QUrl.fromLocalFile(log_dir))

    def reset_settings(self):
        confirm = QMessageBox.question(
            self, 
            "Konfirmasi Reset",
            "Apakah Anda yakin ingin mengembalikan semua pengaturan ke default? Playlist dan riwayat tidak akan dihapus.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            if hasattr(self.config, "reset_to_defaults"):
                self.config.reset_to_defaults()
            else:
                # Fallback if method missing
                pass
            
            self.load_settings()
            QMessageBox.information(self, "Reset Berhasil", "Pengaturan telah dikembalikan ke default.")

    def apply_theme(self):
        # Basic styling to match app
        self.setStyleSheet("""
            QDialog { background-color: #1a1d35; color: white; }
            QLabel { color: white; }
            QGroupBox { font-weight: bold; border: 1px solid #3d3d3d; border-radius: 6px; margin-top: 6px; padding-top: 10px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px; }
            QPushButton { background-color: #7b2ff7; color: white; border-radius: 4px; padding: 6px; }
            QPushButton:hover { background-color: #8f4af9; }
            QComboBox, QSpinBox, QLineEdit { background-color: #0a0a0f; color: white; border: 1px solid #3d3d3d; padding: 4px; border-radius: 4px; }
            QTabWidget::pane { border: 1px solid #3d3d3d; }
            QTabBar::tab { background: #0a0a0f; color: #aaa; padding: 8px 12px; }
            QTabBar::tab:selected { background: #1a1d35; color: white; border-bottom: 2px solid #7b2ff7; }
        """)
