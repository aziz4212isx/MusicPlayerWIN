import sys
import traceback
import json
import os
from typing import Optional, Callable, Dict, List
from enum import Enum
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from PyQt5.QtWidgets import QMessageBox
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ErrorSeverity(Enum):
    """Error severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ErrorCategory(Enum):
    """Error categories for better handling"""
    CONFIGURATION = "configuration"
    VLC = "vlc"
    AUDIO = "audio"
    UI = "ui"
    NETWORK = "network"
    FILESYSTEM = "filesystem"
    UNKNOWN = "unknown"


@dataclass
class ErrorInfo:
    """Structured error information"""
    category: ErrorCategory
    severity: ErrorSeverity
    message: str
    technical_details: str
    user_message: str
    suggested_actions: list
    can_recover: bool
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()


class AppException(Exception):
    """Base exception for application"""
    
    def __init__(self,
                 message: str,
                 category: ErrorCategory = ErrorCategory.UNKNOWN,
                 severity: ErrorSeverity = ErrorSeverity.ERROR,
                 user_message: str = None,
                 suggested_actions: list = None,
                 can_recover: bool = False,
                 recovery_action: Callable = None):
        
        super().__init__(message)
        self.category = category
        self.severity = severity
        self.user_message = user_message or message
        self.suggested_actions = suggested_actions or []
        self.can_recover = can_recover
        self.recovery_action = recovery_action


class VLCNotFoundException(AppException):
    """VLC not found exception"""
    def __init__(self):
        super().__init__(
            message="VLC Media Player installation not found",
            category=ErrorCategory.VLC,
            severity=ErrorSeverity.ERROR,
            user_message="VLC Media Player tidak ditemukan di komputer Anda.",
            suggested_actions=[
                "Klik 'Download VLC' untuk mengunduh otomatis",
                "Atau klik 'Locate VLC' jika sudah terinstall",
                "Atau lanjutkan tanpa audio (Safe Mode)"
            ],
            can_recover=True
        )


class ConfigurationException(AppException):
    """Configuration related exceptions"""
    def __init__(self, message: str, can_recover: bool = True):
        super().__init__(
            message=message,
            category=ErrorCategory.CONFIGURATION,
            severity=ErrorSeverity.ERROR,
            user_message="Terjadi kesalahan pada konfigurasi aplikasi.",
            suggested_actions=[
                "Reset konfigurasi ke default",
                "Periksa file config.json",
                "Hubungi support jika masalah berlanjut"
            ],
            can_recover=can_recover
        )


class NetworkException(AppException):
    """Network related exceptions"""
    def __init__(self, message: str):
        super().__init__(
            message=message,
            category=ErrorCategory.NETWORK,
            severity=ErrorSeverity.WARNING,
            user_message="Terjadi kesalahan koneksi jaringan.",
            suggested_actions=[
                "Periksa koneksi internet Anda",
                "Coba lagi beberapa saat",
                "Gunakan mode offline jika tersedia"
            ],
            can_recover=True
        )


class ErrorHandler:
    """
    Centralized error handling
    
    Usage:
        try:
            risky_operation()
        except Exception as e:
            error_handler.handle_error(e, context="operation_name")
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.logger = get_logger(__name__)
            self.error_history = []
            self.crash_dump_enabled = True
            self.crash_dump_dir = self._get_crash_dump_dir()
            self.initialized = True
    
    def _get_crash_dump_dir(self) -> Path:
        """Get crash dump directory"""
        if getattr(sys, 'frozen', False):
            # Production
            if sys.platform == "win32":
                base = Path(os.getenv("APPDATA"))
            else:
                base = Path.home() / ".config"
            crash_dir = base / "AudioPlayer" / "crash_dumps"
        else:
            # Development
            # Assuming this file is in src/utils/
            # We want project_root/crash_dumps
            crash_dir = Path(__file__).parent.parent.parent / "crash_dumps"
        
        crash_dir.mkdir(parents=True, exist_ok=True)
        return crash_dir
    
    def handle_error(self,
                     exception: Exception,
                     context: str = "",
                     show_dialog: bool = True,
                     can_continue: bool = True) -> bool:
        """
        Handle error with appropriate strategy
        
        Args:
            exception: The exception to handle
            context: Context where error occurred
            show_dialog: Show error dialog to user
            can_continue: Can application continue after error
        
        Returns:
            True if error handled/recovered
        """
        
        # 1. Log error
        self.log_error(exception, context)
        
        # 2. Get error info
        error_info = self.get_error_info(exception)
        
        # 3. Save to history
        self.error_history.append(error_info)
        
        # 4. Attempt recovery
        if error_info.can_recover and isinstance(exception, AppException):
            if exception.recovery_action:
                try:
                    exception.recovery_action()
                    self.logger.info("Error recovery successful")
                    return True
                except Exception as recovery_error:
                    self.logger.error(f"Recovery failed: {recovery_error}")
        
        # 5. Show user dialog
        if show_dialog:
            self.show_error_dialog(error_info, can_continue)
        
        # 6. Create crash dump if critical
        if error_info.severity == ErrorSeverity.CRITICAL:
            self.create_crash_dump(exception, context, error_info)
        
        return False
    
    def get_error_info(self, exception: Exception) -> ErrorInfo:
        """Extract structured error info from exception"""
        
        if isinstance(exception, AppException):
            return ErrorInfo(
                category=exception.category,
                severity=exception.severity,
                message=str(exception),
                technical_details=traceback.format_exc(),
                user_message=exception.user_message,
                suggested_actions=exception.suggested_actions,
                can_recover=exception.can_recover
            )
        
        # Handle standard exceptions
        category = ErrorCategory.UNKNOWN
        severity = ErrorSeverity.ERROR
        user_message = "Terjadi kesalahan yang tidak terduga."
        suggested_actions = [
            "Coba restart aplikasi",
            "Periksa log file untuk detail",
            "Hubungi support jika masalah berlanjut"
        ]
        
        # Categorize based on exception type
        if isinstance(exception, FileNotFoundError):
            category = ErrorCategory.FILESYSTEM
            user_message = "File tidak ditemukan."
            suggested_actions = ["Periksa apakah file masih ada", "Restore dari backup"]
        
        elif isinstance(exception, PermissionError):
            category = ErrorCategory.FILESYSTEM
            user_message = "Tidak memiliki izin akses."
            suggested_actions = ["Jalankan sebagai administrator", "Periksa hak akses file"]
        
        elif isinstance(exception, (ConnectionError, TimeoutError)):
            category = ErrorCategory.NETWORK
            severity = ErrorSeverity.WARNING
            user_message = "Koneksi jaringan bermasalah."
            suggested_actions = ["Periksa koneksi internet", "Coba lagi"]
        
        return ErrorInfo(
            category=category,
            severity=severity,
            message=str(exception),
            technical_details=traceback.format_exc(),
            user_message=user_message,
            suggested_actions=suggested_actions,
            can_recover=False
        )
    
    def show_error_dialog(self, error_info: ErrorInfo, can_continue: bool):
        """Show user-friendly error dialog"""
        
        # Need to ensure QApplication exists
        from PyQt5.QtWidgets import QApplication
        if not QApplication.instance():
            return

        msg = QMessageBox()
        
        # Set icon based on severity
        icon_map = {
            ErrorSeverity.CRITICAL: QMessageBox.Critical,
            ErrorSeverity.ERROR: QMessageBox.Warning,
            ErrorSeverity.WARNING: QMessageBox.Warning,
            ErrorSeverity.INFO: QMessageBox.Information
        }
        msg.setIcon(icon_map.get(error_info.severity, QMessageBox.Warning))
        
        msg.setWindowTitle(f"{error_info.category.value.title()} Error")
        msg.setText(error_info.user_message)
        
        # Add suggested actions
        if error_info.suggested_actions:
            actions_text = "\n\nSaran:\n" + "\n".join(
                f"• {action}" for action in error_info.suggested_actions
            )
            msg.setInformativeText(actions_text)
        
        # Add technical details
        msg.setDetailedText(error_info.technical_details)
        
        # Buttons
        if can_continue:
            msg.setStandardButtons(QMessageBox.Ok | QMessageBox.Close)
            msg.button(QMessageBox.Ok).setText("Lanjutkan")
            msg.button(QMessageBox.Close).setText("Tutup Aplikasi")
        else:
            msg.setStandardButtons(QMessageBox.Close)
        
        result = msg.exec_()
        
        if result == QMessageBox.Close and not can_continue:
            sys.exit(1)
    
    def log_error(self, exception: Exception, context: str):
        """Log error with full details"""
        self.logger.error(
            f"Error in {context}: {str(exception)}",
            exc_info=True,
            extra={'context': context}
        )
    
    def create_crash_dump(self, exception: Exception, context: str, error_info: ErrorInfo):
        """Create crash dump file for debugging"""
        if not self.crash_dump_enabled:
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dump_file = self.crash_dump_dir / f"crash_{timestamp}.json"
            
            dump_data = {
                "timestamp": error_info.timestamp,
                "context": context,
                "error_info": {
                    "category": error_info.category.value,
                    "severity": error_info.severity.value,
                    "message": error_info.message,
                    "user_message": error_info.user_message,
                    "suggested_actions": error_info.suggested_actions,
                    "can_recover": error_info.can_recover
                },
                "exception": {
                    "type": type(exception).__name__,
                    "message": str(exception),
                    "traceback": error_info.technical_details
                },
                "system_info": {
                    "platform": sys.platform,
                    "python_version": sys.version,
                    "executable": sys.executable
                }
            }
            
            with open(dump_file, 'w', encoding='utf-8') as f:
                json.dump(dump_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Crash dump created: {dump_file}")
            
        except Exception as e:
            self.logger.error(f"Failed to create crash dump: {e}")
    
    def get_error_statistics(self) -> dict:
        """Get error statistics for analytics"""
        stats = {
            "total": len(self.error_history),
            "by_category": {},
            "by_severity": {}
        }
        
        for error in self.error_history:
            # Count by category
            cat = error.category.value
            stats["by_category"][cat] = stats["by_category"].get(cat, 0) + 1
            
            # Count by severity
            sev = error.severity.value
            stats["by_severity"][sev] = stats["by_severity"].get(sev, 0) + 1
        
        return stats


# Global error handler instance
error_handler = ErrorHandler()


def handle_exceptions(func):
    """Decorator to auto-handle exceptions"""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            error_handler.handle_error(
                e,
                context=f"{func.__module__}.{func.__name__}"
            )
            raise
    return wrapper
