import sys
import os
import traceback
from PyQt5.QtWidgets import QApplication, QMessageBox, QFileDialog
from PyQt5.QtGui import QIcon, QFontDatabase

# Import logger FIRST
from src.utils.logger import get_logger, log_execution_time, LogContext
from src.utils.error_handler import error_handler, handle_exceptions, ErrorInfo, ErrorSeverity

# Initialize logger
logger = get_logger(__name__)

from src.utils.vlc_manager import VLCManager
from src.ui.vlc_download_dialog import VLCDownloadDialog, VLCDownloadWorker
from src.utils.config import ConfigManager
from src.ui.splash_screen import SplashScreen
import time

# Initialize Config
config_mgr = ConfigManager()

# Initialize VLC Manager
vlc_manager = VLCManager(config_mgr)

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)

def load_fonts():
    """Load custom fonts from assets/fonts directory"""
    font_dir = resource_path(os.path.join("src", "assets", "fonts"))
    if not os.path.exists(font_dir):
        # Create directory if it doesn't exist to help user
        try:
            os.makedirs(font_dir)
            logger.info(f"Created font directory at: {font_dir}")
        except Exception as e:
            logger.error(f"Could not create font directory: {e}")
        return

    loaded = []
    try:
        for filename in os.listdir(font_dir):
            if filename.lower().endswith((".ttf", ".otf")):
                font_path = os.path.join(font_dir, filename)
                id = QFontDatabase.addApplicationFont(font_path)
                if id < 0:
                    logger.warning(f"Failed to load font: {filename}")
                else:
                    families = QFontDatabase.applicationFontFamilies(id)
                    loaded.extend(families)
        
        if loaded:
            logger.info(f"Loaded fonts: {', '.join(loaded)}")
        else:
            logger.warning("No fonts loaded. Place .ttf/.otf files in src/assets/fonts/")
    except Exception as e:
        logger.error(f"Error loading fonts: {e}", exc_info=True)

def handle_vlc_setup(splash=None):
    """Handle VLC detection, download, and registration"""
    logger.info("Starting VLC setup...")
    
    if splash:
        splash.update_progress(30, "Checking VLC installation...")
    
    # 1. Try to find existing VLC
    if vlc_manager.find_vlc():
        if splash:
            splash.update_progress(40, "VLC found, registering...")
        return vlc_manager.register_vlc()
    
    # 2. If not found, ask user
    logger.info("VLC not found automatically. Asking user...")
    
    if splash:
        splash.hide()
    
    msg = QMessageBox()
    msg.setIcon(QMessageBox.Warning)
    msg.setWindowTitle("VLC Not Found")
    msg.setText("Aplikasi tidak dapat menemukan instalasi VLC Media Player.")
    msg.setInformativeText(
        "VLC diperlukan untuk memutar audio.\n\n"
        "Apa yang ingin Anda lakukan?"
    )
    
    btn_download = msg.addButton("Download VLC (Portable)", QMessageBox.ActionRole)
    btn_locate = msg.addButton("Cari Folder VLC...", QMessageBox.ActionRole)
    btn_safe = msg.addButton("Lanjut Tanpa Audio", QMessageBox.ActionRole)
    btn_exit = msg.addButton("Keluar", QMessageBox.RejectRole)
    
    msg.exec_()
    clicked = msg.clickedButton()
    
    result = False
    if clicked == btn_download:
        result = download_vlc_gui()
        
    elif clicked == btn_locate:
        directory = QFileDialog.getExistingDirectory(
            None, 
            "Pilih Folder Instalasi VLC (cari folder yang ada libvlc.dll)"
        )
        if directory and vlc_manager.validate_vlc_installation(directory):
            # Manually set path and register
            vlc_manager.vlc_info = vlc_manager.VLCInfo(
                path=directory,
                version=vlc_manager.get_vlc_version(directory) or "unknown",
                is_portable=False,
                is_valid=True
            )
            config_mgr.set("vlc_path", directory)
            result = vlc_manager.register_vlc()
        elif directory:
            QMessageBox.critical(None, "Error", "Folder yang dipilih tidak valid.")
            return handle_vlc_setup(splash) # Retry
            
    elif clicked == btn_safe:
        logger.warning("User chose Safe Mode (No Audio)")
        result = True
    
    if splash and result:
        splash.show()
        splash.update_progress(50, "VLC setup complete...")
        
    return result

def download_vlc_gui():
    """Show download dialog and run worker"""
    dialog = VLCDownloadDialog()
    worker = VLCDownloadWorker(vlc_manager)
    
    # Connect signals
    worker.progress.connect(dialog.update_progress)
    worker.status.connect(dialog.set_status)
    
    # Use a mutable list to store result from inner scope
    result = [False]
    
    def on_finished(success):
        result[0] = success
        if success:
            dialog.accept()
        else:
            dialog.reject()
    
    worker.finished.connect(on_finished)
    
    # Start download
    worker.start()
    dialog.exec_()
    
    if result[0]:
        # Registration is already handled in manager for download
        return vlc_manager.register_vlc()
    
    if dialog.cancelled:
        return handle_vlc_setup() # Back to options
        
    return False

def main():
    logger.info("Starting application...")
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Setup Splash Screen
    icon_path = resource_path(os.path.join("src", "assets", "app_icon.png"))
    splash = SplashScreen(icon_path)
    splash.show()
    app.processEvents()
    
    splash.update_progress(10, "Loading fonts...")
    # Load Fonts
    load_fonts()
    
    splash.update_progress(20, "Setting up environment...")
    
    # Set App Icon
    if os.path.exists(icon_path):
        logger.info(f"Setting icon from: {icon_path}")
        app.setWindowIcon(QIcon(icon_path))
    else:
        logger.warning(f"Icon not found at: {icon_path}")
    
    # Setup VLC Environment
    if not handle_vlc_setup(splash):
        logger.info("Exiting application due to missing VLC")
        sys.exit(1)
    
    logger.info("VLC setup phase complete")
    splash.update_progress(60, "Initializing UI...")
    
    try:
        logger.info("Importing MainWindow...")
        # Heavy import
        from src.ui.mainwindow import MainWindow
        
        splash.update_progress(80, "Creating window...")
        logger.info("Creating MainWindow...")
        window = MainWindow()
        
        splash.update_progress(90, "Finalizing...")
        logger.info("Showing MainWindow...")
        window.show()
        
        splash.update_progress(100, "Ready!")
        splash.finish(window)
        
        logger.info("Entering event loop...")
        sys.exit(app.exec_())
    except Exception as e:
        logger.critical(f"CRITICAL STARTUP ERROR: {e}", exc_info=True)
        # Use centralized error handler
        error_handler.handle_error(
            e,
            context="Startup",
            show_dialog=True,
            can_continue=False
        )
        sys.exit(1)

if __name__ == "__main__":
    main()
