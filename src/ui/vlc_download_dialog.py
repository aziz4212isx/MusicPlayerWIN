from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QProgressBar, QPushButton)
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QFont
from src.utils.logger import get_logger

logger = get_logger(__name__)


class VLCDownloadDialog(QDialog):
    """Dialog to show VLC download progress"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Mengunduh VLC Media Player")
        self.setModal(True)
        self.setFixedSize(500, 200)
        
        self.setup_ui()
        self.cancelled = False
    
    def setup_ui(self):
        """Create UI elements"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("Mengunduh VLC Media Player")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Status label
        self.status_label = QLabel("Memulai download...")
        layout.addWidget(self.status_label)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        layout.addWidget(self.progress_bar)
        
        # Download info
        self.info_label = QLabel("0 MB / 0 MB")
        self.info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.info_label)
        
        # Cancel button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.cancel_button = QPushButton("Batal")
        self.cancel_button.clicked.connect(self.cancel_download)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
    
    def update_progress(self, downloaded: int, total: int):
        """
        Update progress bar
        
        Args:
            downloaded: Bytes downloaded
            total: Total bytes
        """
        if total > 0:
            percentage = int((downloaded / total) * 100)
            self.progress_bar.setValue(percentage)
            
            downloaded_mb = downloaded / (1024 * 1024)
            total_mb = total / (1024 * 1024)
            
            self.info_label.setText(f"{downloaded_mb:.1f} MB / {total_mb:.1f} MB")
            self.status_label.setText(f"Mengunduh... {percentage}%")
    
    def set_status(self, status: str):
        """Set status message"""
        self.status_label.setText(status)
    
    def cancel_download(self):
        """Cancel download"""
        self.cancelled = True
        self.reject()


class VLCDownloadWorker(QThread):
    """Worker thread to download VLC in background"""
    
    progress = pyqtSignal(int, int)  # downloaded, total
    status = pyqtSignal(str)  # status message
    finished = pyqtSignal(bool)  # success
    error = pyqtSignal(str)  # error message
    
    def __init__(self, vlc_manager):
        super().__init__()
        self.vlc_manager = vlc_manager
        self.logger = get_logger(__name__)
    
    def run(self):
        """Download VLC in background thread"""
        try:
            self.status.emit("Memulai download VLC...")
            
            def progress_callback(downloaded, total):
                self.progress.emit(downloaded, total)
            
            success = self.vlc_manager.download_vlc(
                progress_callback=progress_callback
            )
            
            if success:
                self.status.emit("Download selesai!")
                self.finished.emit(True)
            else:
                self.error.emit("Download gagal. Silakan coba lagi.")
                self.finished.emit(False)
                
        except Exception as e:
            self.logger.error(f"Error in download worker: {e}", exc_info=True)
            self.error.emit(f"Error: {str(e)}")
            self.finished.emit(False)
