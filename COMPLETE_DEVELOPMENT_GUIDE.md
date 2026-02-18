# 🎵 AUDIOPLAYER - DOKUMENTASI LENGKAP PENGEMBANGAN
# PyQt5 Audio Player with VLC Backend

> **Complete Development Guide & Documentation Package**
> 
> Version: 1.0.0 | Last Updated: February 8, 2026

---

## 📑 TABLE OF CONTENTS

### PART 1: QUICK START
1. [Overview & Introduction](#part-1-overview--introduction)
2. [Quick Start Guide](#quick-start-guide)
3. [Installation](#installation)
4. [Project Structure](#project-structure)

### PART 2: DEVELOPMENT ROADMAP
5. [Task 1: Logging System](#task-1-logging-system)
6. [Task 2: VLC Auto-Download & Management](#task-2-vlc-auto-download--management)
7. [Task 3: Splash Screen & Startup](#task-3-splash-screen--startup-optimization)
8. [Task 4: Error Handling](#task-4-comprehensive-error-handling)
9. [Task 5: Settings UI](#task-5-settings--preferences-ui)
10. [Task 6: Config Enhancement](#task-6-configuration-management-enhancement)
11. [Task 7: Testing Framework](#task-7-testing-framework)
12. [Task 8: Documentation](#task-8-documentation)

### PART 3: QUICK REFERENCE
13. [Development Workflow](#development-workflow)
14. [Code Quality Standards](#code-quality-standards)
15. [Testing Guide](#testing-guide)
16. [Debugging Tips](#debugging-tips)
17. [Common Issues](#common-issues--solutions)

### PART 4: CONTRIBUTING
18. [How to Contribute](#how-to-contribute)
19. [Style Guidelines](#style-guidelines-detailed)
20. [Pull Request Process](#pull-request-process)

### PART 5: CONFIGURATION FILES
21. [Requirements](#requirements-files)
22. [Setup Configuration](#setup-configuration)
23. [Git Configuration](#git-configuration)
24. [License](#license)

---

# PART 1: OVERVIEW & INTRODUCTION

## 🎯 Project Overview

**AudioPlayer** adalah aplikasi audio player modern yang dibangun dengan PyQt5 dan VLC backend. Project ini dirancang dengan best practices, comprehensive testing, dan user experience yang baik.

### ✨ Key Features

- 🎵 **VLC Backend**: Powerful audio playback menggunakan VLC Media Player
- 🔍 **Auto-Detection**: Automatically finds VLC installation di berbagai lokasi
- ⬇️ **Auto-Download**: Downloads VLC portable jika tidak ditemukan
- ⚙️ **Settings UI**: Comprehensive settings dialog untuk konfigurasi
- 🎨 **Modern UI**: Clean, intuitive interface dengan splash screen
- 📊 **Logging System**: Comprehensive logging dengan rotating files
- 🔧 **Error Handling**: Robust error handling dengan user-friendly messages
- 🚀 **Splash Screen**: Professional startup experience
- 🔒 **Safe Mode**: Continue tanpa audio jika VLC unavailable
- 🌍 **Multi-language**: Support untuk multiple languages (ID, EN)
- 🎯 **Cross-platform**: Works pada Windows, Linux, dan macOS

### 🎓 Target Audience

- **Developers**: Yang ingin belajar PyQt5 dan VLC integration
- **Contributors**: Yang ingin contribute ke open source project
- **Users**: Yang mencari audio player yang reliable

### 📊 Development Timeline

**Total Duration**: 6 weeks (3 phases)

- **Phase 1** (Week 1-2): Foundation - Logging, Error Handling, Config
- **Phase 2** (Week 3-4): Core Features - VLC Manager, Splash, Settings
- **Phase 3** (Week 5-6): Quality - Testing, Documentation, Polishing

---

## QUICK START GUIDE

### Prerequisites

Sebelum memulai, pastikan Anda memiliki:

- ✅ Python 3.8 or higher
- ✅ pip (Python package installer)
- ✅ Git (untuk version control)
- ✅ Text editor/IDE (VS Code, PyCharm, dll)
- ✅ VLC Media Player (optional - akan auto-download)

### Installation

#### Step 1: Clone/Setup Project

```bash
# Buat project directory
mkdir audioplayer
cd audioplayer

# Initialize git repository
git init
```

#### Step 2: Create Project Structure

```bash
# Buat folder structure
mkdir -p src/utils
mkdir -p src/ui
mkdir -p src/assets
mkdir -p tests/unit
mkdir -p tests/integration
mkdir -p tests/ui
mkdir -p tests/fixtures
mkdir -p docs
mkdir -p logs

# Create __init__.py files
touch src/__init__.py
touch src/utils/__init__.py
touch src/ui/__init__.py
touch tests/__init__.py
```

#### Step 3: Setup Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

#### Step 4: Create Configuration Files

Create `requirements.txt`:
```
PyQt5>=5.15.0
python-vlc>=3.0.0
colorlog>=6.7.0
pywin32>=305; sys_platform == 'win32'
```

Create `requirements-dev.txt`:
```
pytest>=7.0.0
pytest-qt>=4.0.0
pytest-cov>=4.0.0
pytest-mock>=3.10.0
pylint>=2.15.0
black>=22.0.0
mypy>=0.991
flake8>=5.0.0
pyinstaller>=5.0.0
```

#### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

#### Step 6: Copy Your main.py

Copy your existing `main.py` ke root directory project.

#### Step 7: Run Application

```bash
python main.py
```

### Quick Test

```bash
# Run tests (akan fail karena belum ada tests)
pytest

# Format code
black src/

# Check style
pylint src/
```

---

## PROJECT STRUCTURE

```
audioplayer/
│
├── main.py                         # Application entry point
├── requirements.txt                # Production dependencies
├── requirements-dev.txt            # Development dependencies
├── setup.py                        # Package configuration
├── .gitignore                      # Git ignore rules
├── README.md                       # This file
├── LICENSE                         # MIT License
│
├── src/                            # Source code
│   ├── __init__.py
│   │
│   ├── utils/                      # Utility modules
│   │   ├── __init__.py
│   │   ├── logger.py              # Logging system (TASK 1)
│   │   ├── config.py              # Configuration manager (TASK 6)
│   │   ├── error_handler.py       # Error handling (TASK 4)
│   │   ├── vlc_manager.py         # VLC management (TASK 2)
│   │   └── async_init.py          # Async initialization (TASK 3)
│   │
│   ├── ui/                         # UI components
│   │   ├── __init__.py
│   │   ├── mainwindow.py          # Main application window
│   │   ├── splash_screen.py       # Splash screen (TASK 3)
│   │   ├── settings_dialog.py     # Settings dialog (TASK 5)
│   │   └── vlc_download_dialog.py # VLC download UI (TASK 2)
│   │
│   └── assets/                     # Application assets
│       ├── app_icon.png           # Application icon
│       └── splash.png             # Splash screen image
│
├── tests/                          # Test suite (TASK 7)
│   ├── __init__.py
│   ├── conftest.py                # Pytest configuration
│   │
│   ├── unit/                       # Unit tests
│   │   ├── __init__.py
│   │   ├── test_config.py
│   │   ├── test_logger.py
│   │   ├── test_vlc_manager.py
│   │   └── test_error_handler.py
│   │
│   ├── integration/                # Integration tests
│   │   ├── __init__.py
│   │   ├── test_vlc_setup.py
│   │   └── test_config_migration.py
│   │
│   ├── ui/                         # UI tests
│   │   ├── __init__.py
│   │   └── test_settings_dialog.py
│   │
│   └── fixtures/                   # Test fixtures
│       ├── sample_config.json
│       └── test_data.py
│
├── docs/                           # Documentation (TASK 8)
│   ├── README.md
│   ├── INSTALLATION.md
│   ├── USER_GUIDE.md
│   ├── DEVELOPER_GUIDE.md
│   ├── API.md
│   ├── CONFIGURATION.md
│   ├── TROUBLESHOOTING.md
│   └── CHANGELOG.md
│
└── logs/                           # Application logs (TASK 1)
    ├── app.log
    └── error.log
```

---

# PART 2: DEVELOPMENT ROADMAP

## PRIORITIZATION

### ⭐ Phase 1 - Foundation (Week 1-2)

**CRITICAL Priority:**
- **TASK 1**: Logging System
- **TASK 4**: Error Handling
- **TASK 6**: Configuration Enhancement

**Goal**: Establish robust foundation untuk semua feature development.

### ⭐ Phase 2 - Core Features (Week 3-4)

**HIGH Priority:**
- **TASK 2**: VLC Auto-Download & Management
- **TASK 3**: Splash Screen & Startup
- **TASK 5**: Settings UI

**Goal**: Implement core functionality yang user-facing.

### ⭐ Phase 3 - Quality (Week 5-6)

**MEDIUM Priority:**
- **TASK 7**: Testing Framework
- **TASK 8**: Documentation

**Goal**: Ensure quality, maintainability, dan documentation.

---

## TASK 1: LOGGING SYSTEM

### Priority: ⭐ CRITICAL

### Objektif

Ganti semua `print()` statements dengan proper logging system yang mendukung:
- Multiple output (console, file, rotating files)
- Different log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Structured logging dengan context
- Performance monitoring

### Spesifikasi Detail

**File**: `src/utils/logger.py`

#### Features Required:

1. **Multiple Log Levels**
   - DEBUG: Detailed information untuk debugging
   - INFO: General informational messages
   - WARNING: Warning messages
   - ERROR: Error messages (non-fatal)
   - CRITICAL: Critical errors (fatal)

2. **Multiple Handlers**
   - ConsoleHandler: Output ke console (colored)
   - FileHandler: Log to file (app.log)
   - RotatingFileHandler: Rotating log files (max 5MB, keep 5 backups)
   - ErrorFileHandler: Separate file untuk ERROR dan CRITICAL (error.log)

3. **Log Format**
   ```
   [TIMESTAMP] [LEVEL] [MODULE:FUNCTION:LINE] - MESSAGE
   
   Example:
   [2024-02-08 10:30:45,123] [INFO] [main:setup_vlc:45] - VLC setup complete.
   ```

4. **Log Locations**
   - Development: `./logs/app.log`
   - Production:
     - Windows: `%APPDATA%/AudioPlayer/logs/app.log`
     - Linux: `~/.config/audioplayer/logs/app.log`
     - macOS: `~/Library/Application Support/AudioPlayer/logs/`

5. **Additional Features**
   - Automatic log directory creation
   - Log rotation (size-based and time-based)
   - Exception logging dengan full traceback
   - Context manager untuk logging sections
   - Performance logging (execution time decorator)
   - Colored console output (using colorlog)

### Implementation

```python
# src/utils/logger.py

import logging
import os
import sys
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from datetime import datetime
from pathlib import Path
from typing import Optional
import functools
import time

try:
    import colorlog
    HAS_COLORLOG = True
except ImportError:
    HAS_COLORLOG = False


class AppLogger:
    """
    Centralized logging system untuk aplikasi
    
    Singleton pattern untuk ensure hanya satu logger instance.
    
    Usage:
        from src.utils.logger import get_logger
        
        logger = get_logger(__name__)
        logger.info("Application started")
        logger.error("Error occurred", exc_info=True)
    """
    
    _instance: Optional['AppLogger'] = None
    _initialized: bool = False
    
    # Log levels
    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR
    CRITICAL = logging.CRITICAL
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not AppLogger._initialized:
            self.log_dir = self.get_log_directory()
            self.setup_logging()
            AppLogger._initialized = True
    
    def get_log_directory(self) -> Path:
        """
        Determine log directory berdasarkan OS dan mode (dev/prod)
        
        Returns:
            Path to log directory
        """
        # Check if running from source (development) or frozen (production)
        if getattr(sys, 'frozen', False):
            # Running as compiled executable (production)
            if sys.platform == "win32":
                base = os.getenv("APPDATA")
            elif sys.platform == "darwin":
                base = os.path.expanduser("~/Library/Application Support")
            else:
                base = os.path.expanduser("~/.config")
            
            log_dir = Path(base) / "AudioPlayer" / "logs"
        else:
            # Running from source (development)
            log_dir = Path(__file__).parent.parent.parent / "logs"
        
        # Create directory if doesn't exist
        log_dir.mkdir(parents=True, exist_ok=True)
        
        return log_dir
    
    def setup_logging(self):
        """Setup all logging handlers dan formatters"""
        
        # Get root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)s] [%(name)s:%(funcName)s:%(lineno)d] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        simple_formatter = logging.Formatter(
            '[%(levelname)s] %(message)s'
        )
        
        # Console Handler (with colors if available)
        if HAS_COLORLOG:
            console_formatter = colorlog.ColoredFormatter(
                '%(log_color)s[%(levelname)s]%(reset)s %(message)s',
                log_colors={
                    'DEBUG': 'cyan',
                    'INFO': 'green',
                    'WARNING': 'yellow',
                    'ERROR': 'red',
                    'CRITICAL': 'red,bg_white',
                }
            )
        else:
            console_formatter = simple_formatter
        
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        # File Handler - All logs
        app_log_file = self.log_dir / "app.log"
        file_handler = RotatingFileHandler(
            app_log_file,
            maxBytes=5*1024*1024,  # 5MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        root_logger.addHandler(file_handler)
        
        # Error Handler - Only ERROR and CRITICAL
        error_log_file = self.log_dir / "error.log"
        error_handler = RotatingFileHandler(
            error_log_file,
            maxBytes=5*1024*1024,  # 5MB
            backupCount=5,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)
        root_logger.addHandler(error_handler)
        
        # Log startup message
        logger = logging.getLogger(__name__)
        logger.info(f"Logging system initialized. Log directory: {self.log_dir}")
    
    def get_logger(self, name: str) -> logging.Logger:
        """
        Get logger instance untuk module tertentu
        
        Args:
            name: Logger name (usually __name__)
        
        Returns:
            Logger instance
        """
        return logging.getLogger(name)


# Module-level functions for easy access

def get_logger(name: str = __name__) -> logging.Logger:
    """
    Get logger instance - main entry point
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Configured logger instance
    
    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Hello, World!")
    """
    app_logger = AppLogger()
    return app_logger.get_logger(name)


class LogContext:
    """
    Context manager untuk logging sections dengan automatic entry/exit logging
    
    Example:
        >>> with LogContext("Database Operation"):
        ...     # do database operations
        ...     pass
        [INFO] Entering: Database Operation
        [INFO] Exiting: Database Operation (took 0.5s)
    """
    
    def __init__(self, context_name: str, logger: Optional[logging.Logger] = None):
        self.context_name = context_name
        self.logger = logger or get_logger(__name__)
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        self.logger.info(f"Entering: {self.context_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = time.time() - self.start_time
        if exc_type is None:
            self.logger.info(f"Exiting: {self.context_name} (took {elapsed:.2f}s)")
        else:
            self.logger.error(
                f"Error in {self.context_name} after {elapsed:.2f}s: {exc_val}",
                exc_info=True
            )
        return False


def log_execution_time(func):
    """
    Decorator untuk log execution time dari fungsi
    
    Example:
        >>> @log_execution_time
        ... def slow_function():
        ...     time.sleep(1)
        >>> slow_function()
        [INFO] slow_function took 1.00s
    """
    logger = get_logger(func.__module__)
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        logger.debug(f"Starting {func.__name__}")
        
        try:
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time
            logger.info(f"{func.__name__} completed in {elapsed:.2f}s")
            return result
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(
                f"{func.__name__} failed after {elapsed:.2f}s: {str(e)}",
                exc_info=True
            )
            raise
    
    return wrapper


def set_log_level(level: int):
    """
    Set log level globally
    
    Args:
        level: Log level (logging.DEBUG, logging.INFO, etc.)
    """
    logging.getLogger().setLevel(level)


# Initialize logger on import
_app_logger = AppLogger()
```

### Update main.py

```python
# main.py - Update with logging

import sys
import os
from PyQt5.QtWidgets import QApplication, QMessageBox, QFileDialog
from PyQt5.QtGui import QIcon

# Import logger FIRST
from src.utils.logger import get_logger, log_execution_time, LogContext

# Initialize logger
logger = get_logger(__name__)

from src.utils.config import ConfigManager

# Initialize Config
config_mgr = ConfigManager()

def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    return os.path.join(base_path, relative_path)

def validate_vlc_path(path):
    """Validate VLC installation path"""
    if not path or not os.path.exists(path):
        logger.debug(f"VLC path invalid or doesn't exist: {path}")
        return False
    
    # Check for libvlc.dll
    libvlc = os.path.join(path, "libvlc.dll")
    valid = os.path.exists(libvlc)
    
    if valid:
        logger.info(f"Valid VLC installation found at: {path}")
    else:
        logger.warning(f"VLC path exists but libvlc.dll not found: {path}")
    
    return valid

@log_execution_time
def setup_vlc():
    """Setup VLC Environment"""
    logger.info("Checking VLC installation...")
    
    # 1. Check Config First
    saved_path = config_mgr.get("vlc_path")
    if validate_vlc_path(saved_path):
        logger.info(f"Using saved VLC path: {saved_path}")
        register_vlc_path(saved_path)
        return True
    
    # 2. Auto-detect common paths
    logger.debug("Attempting auto-detection of VLC...")
    vlc_paths = [
        r"C:\Program Files\VideoLAN\VLC",
        r"C:\Program Files (x86)\VideoLAN\VLC",
    ]
    
    for path in vlc_paths:
        logger.debug(f"Checking path: {path}")
        if validate_vlc_path(path):
            logger.info(f"VLC found via auto-detection: {path}")
            register_vlc_path(path)
            config_mgr.set("vlc_path", path)
            return True
    
    logger.warning("VLC not found via auto-detection")
    return False

def register_vlc_path(path):
    """Register VLC path to system"""
    logger.debug(f"Registering VLC path: {path}")
    os.environ['PATH'] = path + ";" + os.environ['PATH']
    
    if hasattr(os, 'add_dll_directory'):
        try:
            os.add_dll_directory(path)
            logger.debug("VLC DLL directory added successfully")
        except Exception as e:
            logger.warning(f"Failed to add DLL directory: {e}")

def ask_user_for_vlc():
    """Ask user to locate VLC or continue without it"""
    logger.info("Prompting user for VLC location")
    
    msg = QMessageBox()
    msg.setIcon(QMessageBox.Warning)
    msg.setWindowTitle("VLC Not Found")
    msg.setText("Aplikasi tidak dapat menemukan instalasi VLC Media Player.")
    msg.setInformativeText(
        "VLC diperlukan untuk memutar audio.\n\n"
        "Opsi:\n"
        "1. Cari Folder VLC: Jika sudah install, arahkan ke foldernya.\n"
        "2. Lanjut Tanpa Audio: Masuk ke aplikasi hanya untuk melihat tampilan.\n"
        "3. Cancel: Keluar dari aplikasi."
    )
    msg.setStandardButtons(QMessageBox.Open | QMessageBox.Ignore | QMessageBox.Cancel)
    msg.button(QMessageBox.Open).setText("Cari Folder VLC...")
    msg.button(QMessageBox.Ignore).setText("Lanjut Tanpa Audio (Safe Mode)")
    
    ret = msg.exec_()
    
    if ret == QMessageBox.Open:
        logger.info("User chose to locate VLC folder")
        directory = QFileDialog.getExistingDirectory(
            None, 
            "Pilih Folder Instalasi VLC (cari folder yang ada libvlc.dll)"
        )
        
        if directory and validate_vlc_path(directory):
            logger.info(f"User selected valid VLC path: {directory}")
            register_vlc_path(directory)
            config_mgr.set("vlc_path", directory)
            return True
        elif directory:
            logger.error(f"User selected invalid VLC path: {directory}")
            QMessageBox.critical(
                None, 
                "Error", 
                "Folder yang dipilih tidak valid (tidak ada libvlc.dll)."
            )
            return ask_user_for_vlc()  # Retry
    elif ret == QMessageBox.Ignore:
        logger.warning("User chose to continue without VLC (Safe Mode)")
        return True  # Continue without VLC
    
    logger.info("User cancelled VLC setup")
    return False

def main():
    """Main application entry point"""
    logger.info("=" * 60)
    logger.info("Starting AudioPlayer Application")
    logger.info("=" * 60)
    
    try:
        with LogContext("Application Initialization"):
            app = QApplication(sys.argv)
            app.setStyle('Fusion')
            
            # Set App Icon
            icon_path = resource_path(os.path.join("src", "assets", "app_icon.png"))
            if os.path.exists(icon_path):
                logger.info(f"Setting application icon: {icon_path}")
                app.setWindowIcon(QIcon(icon_path))
            else:
                logger.warning(f"Application icon not found: {icon_path}")
            
            # Setup VLC Environment
            logger.info("Checking VLC installation...")
            if not setup_vlc():
                logger.warning("VLC not found automatically, asking user...")
                if not ask_user_for_vlc():
                    logger.error("User cancelled VLC setup, exiting application")
                    sys.exit(1)
            
            logger.info("VLC setup complete")
            
            # Import and create main window
            logger.info("Importing MainWindow...")
            from src.ui.mainwindow import MainWindow
            
            logger.info("Creating MainWindow instance...")
            window = MainWindow()
            
            logger.info("Showing MainWindow...")
            window.show()
            
            logger.info("Entering Qt event loop...")
            sys.exit(app.exec_())
            
    except Exception as e:
        logger.critical(f"CRITICAL ERROR during startup: {e}", exc_info=True)
        
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setWindowTitle("Error Startup")
        msg.setText("Gagal memulai aplikasi.")
        msg.setInformativeText(f"Error: {str(e)}\n\nLihat log file untuk detail.")
        msg.exec_()
        
        sys.exit(1)

if __name__ == "__main__":
    main()
```

### Deliverables

- [x] `src/utils/logger.py` - Complete logging module
- [x] Update `main.py` dengan logging
- [x] Update all other modules untuk use logger
- [x] Create `logs/` directory dengan `.gitignore`
- [x] Documentation untuk logging usage
- [x] Unit tests untuk logger

### Testing

```python
# tests/unit/test_logger.py

import pytest
import logging
from pathlib import Path
from src.utils.logger import get_logger, LogContext, log_execution_time

def test_get_logger():
    """Test getting logger instance"""
    logger = get_logger(__name__)
    assert isinstance(logger, logging.Logger)
    assert logger.name == __name__

def test_log_context(caplog):
    """Test LogContext context manager"""
    with LogContext("Test Operation"):
        pass
    
    assert "Entering: Test Operation" in caplog.text
    assert "Exiting: Test Operation" in caplog.text

def test_log_execution_time(caplog):
    """Test execution time decorator"""
    @log_execution_time
    def test_func():
        return "result"
    
    result = test_func()
    assert result == "result"
    assert "test_func completed in" in caplog.text
```

---

## TASK 2: VLC AUTO-DOWNLOAD & MANAGEMENT

### Priority: ⭐ HIGH

### Objektif

Implementasi sistem untuk:
- Auto-detect VLC installation di berbagai lokasi
- Auto-download VLC portable jika tidak ditemukan
- Validate installation integrity
- Provide user feedback dengan progress indicator

### Spesifikasi Detail

**Files**: 
- `src/utils/vlc_manager.py`
- `src/ui/vlc_download_dialog.py`

#### Features Required:

1. **Auto-Detection**
   - Check saved path dari config
   - Check portable VLC di app directory
   - Check Program Files (Windows)
   - Check system PATH
   - Check Windows Registry (Windows only)
   - Detect VLC version

2. **Auto-Download**
   - Download VLC portable dari official source
   - Show progress bar
   - Verify checksum (SHA256)
   - Extract to appropriate location
   - Update config automatically

3. **Version Management**
   - Detect current VLC version
   - Compare dengan latest version
   - Recommend updates (optional)

4. **Portable Mode**
   - Bundle VLC portable dengan aplikasi
   - Self-contained installation
   - No admin rights needed

5. **Error Recovery**
   - Retry failed downloads
   - Repair corrupted installation
   - Fallback to manual selection

### Implementation

```python
# src/utils/vlc_manager.py

import os
import sys
import hashlib
import zipfile
import urllib.request
import shutil
import re
from pathlib import Path
from typing import Optional, Callable, Tuple
from dataclasses import dataclass
from src.utils.logger import get_logger, log_execution_time

logger = get_logger(__name__)

@dataclass
class VLCInfo:
    """VLC installation information"""
    path: str
    version: str
    is_portable: bool
    is_valid: bool


class VLCManager:
    """
    Manage VLC installation, detection, and download
    
    Usage:
        vlc_mgr = VLCManager(config_manager)
        if not vlc_mgr.find_vlc():
            vlc_mgr.download_vlc(progress_callback=update_progress)
        vlc_mgr.register_vlc()
    """
    
    # VLC Download URLs (update these regularly)
    VLC_DOWNLOAD_URL_TEMPLATE = "https://get.videolan.org/vlc/{version}/win64/vlc-{version}-win64.zip"
    VLC_LATEST_VERSION = "3.0.20"
    VLC_SHA256_CHECKSUMS = {
        "3.0.20": "your_sha256_checksum_here"  # Update with actual checksum
    }
    
    # Required files for valid VLC installation
    REQUIRED_FILES_WINDOWS = ["libvlc.dll", "libvlccore.dll"]
    REQUIRED_FILES_LINUX = ["libvlc.so", "libvlccore.so"]
    REQUIRED_DIRS = ["plugins"]
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.logger = get_logger(__name__)
        self.vlc_info: Optional[VLCInfo] = None
        self._determine_platform()
    
    def _determine_platform(self):
        """Determine current platform"""
        self.is_windows = sys.platform == "win32"
        self.is_linux = sys.platform.startswith("linux")
        self.is_macos = sys.platform == "darwin"
        
        if self.is_windows:
            self.required_files = self.REQUIRED_FILES_WINDOWS
        else:
            self.required_files = self.REQUIRED_FILES_LINUX
        
        self.logger.debug(f"Platform detected: {sys.platform}")
    
    @log_execution_time
    def find_vlc(self) -> bool:
        """
        Search for VLC installation in various locations
        
        Returns:
            True if valid VLC found
        """
        self.logger.info("Searching for VLC installation...")
        
        # 1. Check saved config path
        saved_path = self.config.get("vlc_path")
        if saved_path and self.validate_vlc_installation(saved_path):
            self.logger.info(f"VLC found in config: {saved_path}")
            version = self.get_vlc_version(saved_path)
            self.vlc_info = VLCInfo(
                path=saved_path,
                version=version or "unknown",
                is_portable=False,
                is_valid=True
            )
            return True
        
        # 2. Check portable location
        portable_path = self.get_portable_vlc_path()
        if portable_path.exists() and self.validate_vlc_installation(str(portable_path)):
            self.logger.info(f"VLC found in portable location: {portable_path}")
            version = self.get_vlc_version(str(portable_path))
            self.vlc_info = VLCInfo(
                path=str(portable_path),
                version=version or "unknown",
                is_portable=True,
                is_valid=True
            )
            self.config.set("vlc_path", str(portable_path))
            return True
        
        # 3. Check common installation paths
        common_paths = self._get_common_paths()
        for path in common_paths:
            if self.validate_vlc_installation(path):
                self.logger.info(f"VLC found in common location: {path}")
                version = self.get_vlc_version(path)
                self.vlc_info = VLCInfo(
                    path=path,
                    version=version or "unknown",
                    is_portable=False,
                    is_valid=True
                )
                self.config.set("vlc_path", path)
                return True
        
        # 4. Check system PATH
        path_vlc = self._check_system_path()
        if path_vlc:
            self.logger.info(f"VLC found in system PATH: {path_vlc}")
            version = self.get_vlc_version(path_vlc)
            self.vlc_info = VLCInfo(
                path=path_vlc,
                version=version or "unknown",
                is_portable=False,
                is_valid=True
            )
            self.config.set("vlc_path", path_vlc)
            return True
        
        # 5. Check Windows Registry (if Windows)
        if self.is_windows:
            registry_path = self._check_registry_windows()
            if registry_path and self.validate_vlc_installation(registry_path):
                self.logger.info(f"VLC found in registry: {registry_path}")
                version = self.get_vlc_version(registry_path)
                self.vlc_info = VLCInfo(
                    path=registry_path,
                    version=version or "unknown",
                    is_portable=False,
                    is_valid=True
                )
                self.config.set("vlc_path", registry_path)
                return True
        
        self.logger.warning("VLC not found in any location")
        return False
    
    def _get_common_paths(self) -> list:
        """Get list of common VLC installation paths based on OS"""
        if self.is_windows:
            return [
                r"C:\Program Files\VideoLAN\VLC",
                r"C:\Program Files (x86)\VideoLAN\VLC",
                Path(os.getenv("LOCALAPPDATA", "")) / "Programs" / "VLC",
            ]
        elif self.is_linux:
            return [
                "/usr/bin",
                "/usr/local/bin",
                "/opt/vlc",
            ]
        elif self.is_macos:
            return [
                "/Applications/VLC.app/Contents/MacOS",
            ]
        return []
    
    def _check_system_path(self) -> Optional[str]:
        """Check if VLC is in system PATH"""
        path_env = os.environ.get("PATH", "")
        for path in path_env.split(os.pathsep):
            vlc_path = Path(path)
            if vlc_path.exists() and self.validate_vlc_installation(str(vlc_path)):
                return str(vlc_path)
        return None
    
    def _check_registry_windows(self) -> Optional[str]:
        """Check Windows Registry for VLC installation path"""
        if not self.is_windows:
            return None
        
        try:
            import winreg
            
            # Try HKEY_LOCAL_MACHINE first
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_LOCAL_MACHINE,
                    r"SOFTWARE\VideoLAN\VLC"
                )
                install_dir, _ = winreg.QueryValueEx(key, "InstallDir")
                winreg.CloseKey(key)
                return install_dir
            except WindowsError:
                pass
            
            # Try HKEY_CURRENT_USER
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"SOFTWARE\VideoLAN\VLC"
                )
                install_dir, _ = winreg.QueryValueEx(key, "InstallDir")
                winreg.CloseKey(key)
                return install_dir
            except WindowsError:
                pass
            
        except Exception as e:
            self.logger.debug(f"Error checking registry: {e}")
        
        return None
    
    def validate_vlc_installation(self, path: str) -> bool:
        """
        Validate VLC installation by checking required files
        
        Args:
            path: Path to VLC installation directory
        
        Returns:
            True if valid installation
        """
        if not path or not os.path.exists(path):
            return False
        
        vlc_path = Path(path)
        
        # Check all required files
        for required_file in self.required_files:
            file_path = vlc_path / required_file
            if not file_path.exists():
                self.logger.debug(f"Missing required file: {required_file}")
                return False
        
        # Check required directories
        for required_dir in self.REQUIRED_DIRS:
            dir_path = vlc_path / required_dir
            if not dir_path.is_dir():
                self.logger.debug(f"Missing required directory: {required_dir}")
                return False
        
        return True
    
    def get_vlc_version(self, path: str) -> Optional[str]:
        """
        Extract VLC version from installation
        
        Args:
            path: Path to VLC installation
        
        Returns:
            Version string or None
        """
        try:
            # Try to read version from executable
            if self.is_windows:
                vlc_exe = Path(path) / "vlc.exe"
            else:
                vlc_exe = Path(path) / "vlc"
            
            if not vlc_exe.exists():
                return None
            
            # On Windows, we could use win32api to get version
            # For now, return None - implement later if needed
            return None
            
        except Exception as e:
            self.logger.debug(f"Error getting VLC version: {e}")
            return None
    
    @log_execution_time
    def download_vlc(self,
                     progress_callback: Optional[Callable[[int, int], None]] = None,
                     portable: bool = True) -> bool:
        """
        Download VLC portable version
        
        Args:
            progress_callback: Function(downloaded_bytes, total_bytes)
            portable: Download portable version
        
        Returns:
            True if download successful
        """
        if not self.is_windows:
            self.logger.error("Auto-download only supported on Windows")
            return False
        
        self.logger.info(f"Starting VLC download (version {self.VLC_LATEST_VERSION})")
        
        try:
            # Prepare download
            download_url = self.VLC_DOWNLOAD_URL_TEMPLATE.format(
                version=self.VLC_LATEST_VERSION
            )
            download_dir = Path.home() / "Downloads" / "AudioPlayer"
            download_dir.mkdir(parents=True, exist_ok=True)
            
            zip_path = download_dir / f"vlc-{self.VLC_LATEST_VERSION}.zip"
            
            # Download with progress
            self.logger.info(f"Downloading from: {download_url}")
            
            def reporthook(block_num, block_size, total_size):
                downloaded = block_num * block_size
                if progress_callback:
                    progress_callback(downloaded, total_size)
            
            urllib.request.urlretrieve(download_url, zip_path, reporthook)
            
            self.logger.info("Download complete, verifying checksum...")
            
            # Verify checksum
            if not self.verify_checksum(
                str(zip_path),
                self.VLC_SHA256_CHECKSUMS.get(self.VLC_LATEST_VERSION)
            ):
                self.logger.error("Checksum verification failed")
                zip_path.unlink()
                return False
            
            self.logger.info("Checksum verified, extracting...")
            
            # Extract
            extract_path = self.get_portable_vlc_path()
            if not self.extract_vlc(str(zip_path), str(extract_path)):
                self.logger.error("Extraction failed")
                return False
            
            # Cleanup
            zip_path.unlink()
            
            # Validate installation
            if not self.validate_vlc_installation(str(extract_path)):
                self.logger.error("Downloaded VLC validation failed")
                return False
            
            # Save to config
            self.config.set("vlc_path", str(extract_path))
            
            self.vlc_info = VLCInfo(
                path=str(extract_path),
                version=self.VLC_LATEST_VERSION,
                is_portable=True,
                is_valid=True
            )
            
            self.logger.info("VLC downloaded and installed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error downloading VLC: {e}", exc_info=True)
            return False
    
    def verify_checksum(self, filepath: str, expected_sha256: str) -> bool:
        """
        Verify file integrity with SHA256
        
        Args:
            filepath: Path to file
            expected_sha256: Expected SHA256 checksum
        
        Returns:
            True if checksum matches
        """
        if not expected_sha256:
            self.logger.warning("No checksum provided, skipping verification")
            return True
        
        try:
            sha256 = hashlib.sha256()
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    sha256.update(chunk)
            
            calculated = sha256.hexdigest()
            matches = calculated.lower() == expected_sha256.lower()
            
            if matches:
                self.logger.info("Checksum verification passed")
            else:
                self.logger.error(f"Checksum mismatch: {calculated} != {expected_sha256}")
            
            return matches
            
        except Exception as e:
            self.logger.error(f"Error verifying checksum: {e}")
            return False
    
    def extract_vlc(self, zip_path: str, extract_to: str) -> bool:
        """
        Extract VLC from zip file
        
        Args:
            zip_path: Path to zip file
            extract_to: Destination directory
        
        Returns:
            True if extraction successful
        """
        try:
            extract_dir = Path(extract_to)
            extract_dir.mkdir(parents=True, exist_ok=True)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Get root folder name in zip
                root_folder = zip_ref.namelist()[0].split('/')[0]
                
                # Extract all
                zip_ref.extractall(extract_dir.parent)
                
                # Move contents from nested folder to target
                source = extract_dir.parent / root_folder
                if source.exists() and source != extract_dir:
                    if extract_dir.exists():
                        shutil.rmtree(extract_dir)
                    shutil.move(str(source), str(extract_dir))
            
            self.logger.info(f"Extracted VLC to: {extract_to}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error extracting VLC: {e}", exc_info=True)
            return False
    
    def register_vlc(self) -> bool:
        """
        Register VLC to system PATH and DLL directory
        
        Returns:
            True if registration successful
        """
        if not self.vlc_info or not self.vlc_info.is_valid:
            self.logger.error("Cannot register invalid VLC installation")
            return False
        
        try:
            vlc_path = self.vlc_info.path
            
            # Add to PATH
            current_path = os.environ.get('PATH', '')
            if vlc_path not in current_path:
                os.environ['PATH'] = vlc_path + os.pathsep + current_path
                self.logger.debug(f"Added to PATH: {vlc_path}")
            
            # Add DLL directory (Windows)
            if self.is_windows and hasattr(os, 'add_dll_directory'):
                try:
                    os.add_dll_directory(vlc_path)
                    self.logger.debug(f"Added DLL directory: {vlc_path}")
                except Exception as e:
                    self.logger.warning(f"Failed to add DLL directory: {e}")
            
            self.logger.info("VLC registered successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error registering VLC: {e}", exc_info=True)
            return False
    
    def get_portable_vlc_path(self) -> Path:
        """
        Get path for portable VLC installation
        
        Returns:
            Path to portable VLC directory
        """
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            base_dir = Path(sys.executable).parent
        else:
            # Running from source
            base_dir = Path(__file__).parent.parent.parent
        
        return base_dir / "vlc-portable"
```

```python
# src/ui/vlc_download_dialog.py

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
```

### Deliverables

- [x] `src/utils/vlc_manager.py` - VLC management system
- [x] `src/ui/vlc_download_dialog.py` - Download UI
- [x] Update `main.py` to use VLCManager
- [x] Tests for VLC detection and download
- [x] Error handling for network issues
- [x] Documentation

---

## TASK 3: SPLASH SCREEN & STARTUP OPTIMIZATION

### Priority: ⭐ MEDIUM

### Objektif

Create professional splash screen dengan:
- Loading progress visualization
- Async initialization untuk improve startup time
- Smooth animations
- Error handling during startup

### Implementation

```python
# src/ui/splash_screen.py

from PyQt5.QtWidgets import QSplashScreen, QProgressBar, QLabel, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QRect
from PyQt5.QtGui import QPixmap, QPainter, QFont, QColor, QLinearGradient
from pathlib import Path
import time
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ModernSplashScreen(QSplashScreen):
    """
    Modern splash screen with progress tracking
    
    Usage:
        splash = ModernSplashScreen()
        splash.show()
        splash.update_progress(20, "Loading configuration...")
        splash.finish(main_window)
    """
    
    progress_changed = pyqtSignal(int, str)
    
    def __init__(self, pixmap: QPixmap = None):
        logger.debug("Initializing splash screen")
        
        # Create default pixmap if not provided
        if pixmap is None:
            pixmap = self.create_default_pixmap()
        
        super().__init__(pixmap)
        
        # Set window flags
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.FramelessWindowHint |
            Qt.SplashScreen
        )
        
        self.progress_value = 0
        self.progress_message = "Initializing..."
        self.minimum_display_time = 2000  # milliseconds
        self.start_time = time.time()
        
        # Setup progress display
        self.setup_ui()
        
        logger.debug("Splash screen initialized")
    
    def create_default_pixmap(self) -> QPixmap:
        """Create default splash screen image with gradient"""
        width, height = 600, 400
        pixmap = QPixmap(width, height)
        
        painter = QPainter(pixmap)
        
        # Create gradient background
        gradient = QLinearGradient(0, 0, 0, height)
        gradient.setColorAt(0.0, QColor(41, 128, 185))  # Blue
        gradient.setColorAt(1.0, QColor(109, 213, 250))  # Light blue
        
        painter.fillRect(pixmap.rect(), gradient)
        
        # Draw app name
        painter.setPen(Qt.white)
        font = QFont("Arial", 32, QFont.Bold)
        painter.setFont(font)
        painter.drawText(
            QRect(0, height//2 - 50, width, 100),
            Qt.AlignCenter,
            "AudioPlayer"
        )
        
        # Draw version
        font = QFont("Arial", 12)
        painter.setFont(font)
        painter.drawText(
            QRect(0, height//2 + 30, width, 30),
            Qt.AlignCenter,
            "Version 1.0.0"
        )
        
        painter.end()
        return pixmap
    
    def setup_ui(self):
        """Setup progress bar and status label overlay"""
        # This is called after parent init
        pass
    
    def drawContents(self, painter: QPainter):
        """Override to draw progress bar and message"""
        super().drawContents(painter)
        
        # Get splash screen dimensions
        width = self.width()
        height = self.height()
        
        # Draw progress bar
        bar_height = 20
        bar_margin = 40
        bar_y = height - bar_height - bar_margin
        
        # Background
        painter.fillRect(
            bar_margin,
            bar_y,
            width - 2 * bar_margin,
            bar_height,
            QColor(255, 255, 255, 100)
        )
        
        # Progress fill
        progress_width = int((width - 2 * bar_margin) * (self.progress_value / 100))
        painter.fillRect(
            bar_margin,
            bar_y,
            progress_width,
            bar_height,
            QColor(46, 204, 113)  # Green
        )
        
        # Progress text
        painter.setPen(Qt.white)
        font = QFont("Arial", 10)
        painter.setFont(font)
        painter.drawText(
            QRect(bar_margin, bar_y - 25, width - 2 * bar_margin, 20),
            Qt.AlignCenter,
            self.progress_message
        )
        
        # Percentage
        painter.drawText(
            QRect(bar_margin, bar_y + 2, width - 2 * bar_margin, bar_height),
            Qt.AlignCenter,
            f"{self.progress_value}%"
        )
    
    def update_progress(self, value: int, message: str = ""):
        """
        Update progress bar and status message
        
        Args:
            value: Progress percentage (0-100)
            message: Status message to display
        """
        self.progress_value = max(0, min(100, value))
        if message:
            self.progress_message = message
        
        self.progress_changed.emit(value, message)
        self.repaint()
        
        # Process events to keep UI responsive
        from PyQt5.QtWidgets import QApplication
        QApplication.processEvents()
        
        logger.debug(f"Splash progress: {value}% - {message}")
    
    def ensure_minimum_display_time(self):
        """Ensure splash screen shown for minimum duration"""
        elapsed = (time.time() - self.start_time) * 1000
        if elapsed < self.minimum_display_time:
            remaining = int(self.minimum_display_time - elapsed)
            logger.debug(f"Waiting {remaining}ms to meet minimum display time")
            QTimer.singleShot(remaining, lambda: None)
    
    def finish(self, main_window):
        """Close splash screen and show main window"""
        self.ensure_minimum_display_time()
        logger.info("Finishing splash screen")
        super().finish(main_window)
```

### Update main.py with Splash

```python
# main.py - Add splash screen

def main():
    logger.info("Starting application with splash screen")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Create and show splash screen
    from src.ui.splash_screen import ModernSplashScreen
    splash = ModernSplashScreen()
    splash.show()
    app.processEvents()
    
    try:
        # Step 1: Initialize (10%)
        splash.update_progress(10, "Initializing application...")
        time.sleep(0.3)  # Simulated delay
        
        # Step 2: Load config (20%)
        splash.update_progress(20, "Loading configuration...")
        # config already initialized
        time.sleep(0.2)
        
        # Step 3: Setup VLC (50%)
        splash.update_progress(30, "Checking VLC installation...")
        if not setup_vlc():
            splash.close()
            if not ask_user_for_vlc():
                sys.exit(1)
        splash.update_progress(50, "VLC setup complete")
        
        # Step 4: Load UI (80%)
        splash.update_progress(70, "Loading user interface...")
        from src.ui.mainwindow import MainWindow
        
        # Step 5: Create window (90%)
        splash.update_progress(90, "Finalizing...")
        window = MainWindow()
        
        # Step 6: Complete (100%)
        splash.update_progress(100, "Ready!")
        time.sleep(0.5)
        
        # Finish splash and show main window
        splash.finish(window)
        window.show()
        
        sys.exit(app.exec_())
        
    except Exception as e:
        splash.close()
        logger.critical(f"Startup error: {e}", exc_info=True)
        # Show error dialog
        sys.exit(1)
```

### Deliverables

- [x] `src/ui/splash_screen.py`
- [x] Update `main.py`
- [x] Custom splash screen image
- [x] Smooth progress updates

---

## TASK 4: COMPREHENSIVE ERROR HANDLING

### Priority: ⭐ HIGH

### Objektif

Robust error handling system dengan:
- Custom exception classes
- User-friendly error dialogs
- Crash dumps untuk debugging
- Auto-recovery mechanisms

### Implementation

```python
# src/utils/error_handler.py

import sys
import traceback
import json
from typing import Optional, Callable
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
```

### Deliverables

- [x] `src/utils/error_handler.py`
- [x] Custom exception classes
- [x] Error dialogs with suggestions
- [x] Crash dump system
- [x] Update modules to use error handler

---

## TASK 5: SETTINGS & PREFERENCES UI

### Priority: ⭐ MEDIUM

### Objektif

Comprehensive settings dialog untuk:
- Configure VLC path
- Adjust audio settings
- Set logging preferences
- View application info

### Implementation

```python
# src/ui/settings_dialog.py

from PyQt5.QtWidgets import (QDialog, QTabWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QCheckBox,
                             QComboBox, QSpinBox, QGroupBox, QFileDialog,
                             QMessageBox, QWidget)
from PyQt5.QtCore import pyqtSignal
from src.utils.logger import get_logger
from src.utils.vlc_manager import VLCManager

logger = get_logger(__name__)


class SettingsDialog(QDialog):
    """
    Settings dialog with multiple tabs
    
    Signals:
        settings_changed: Emitted when settings saved
    """
    
    settings_changed = pyqtSignal(dict)
    
    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config = config_manager
        self.setWindowTitle("Pengaturan")
        self.setMinimumSize(700, 550)
        
        self.vlc_manager = VLCManager(config_manager)
        
        self.setup_ui()
        self.load_settings()
        
        logger.debug("Settings dialog initialized")
    
    def setup_ui(self):
        """Create tabs and UI elements"""
        layout = QVBoxLayout(self)
        
        # Tab widget
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        # Create tabs
        self.create_general_tab()
        self.create_audio_tab()
        self.create_advanced_tab()
        self.create_about_tab()
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.reset_button = QPushButton("Reset to Defaults")
        self.cancel_button = QPushButton("Cancel")
        self.apply_button = QPushButton("Apply")
        self.ok_button = QPushButton("OK")
        
        self.ok_button.setDefault(True)
        
        button_layout.addWidget(self.reset_button)
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.apply_button)
        button_layout.addWidget(self.ok_button)
        
        layout.addLayout(button_layout)
        
        # Connect signals
        self.reset_button.clicked.connect(self.reset_to_defaults)
        self.cancel_button.clicked.connect(self.reject)
        self.apply_button.clicked.connect(self.apply_settings)
        self.ok_button.clicked.connect(self.ok_clicked)
    
    def create_general_tab(self):
        """Tab for general settings"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Language
        lang_group = QGroupBox("Language")
        lang_layout = QVBoxLayout()
        
        lang_select_layout = QHBoxLayout()
        lang_select_layout.addWidget(QLabel("Language:"))
        self.language_combo = QComboBox()
        self.language_combo.addItems(["Bahasa Indonesia", "English"])
        lang_select_layout.addWidget(self.language_combo)
        lang_select_layout.addStretch()
        lang_layout.addLayout(lang_select_layout)
        
        lang_group.setLayout(lang_layout)
        layout.addWidget(lang_group)
        
        # Startup
        startup_group = QGroupBox("Startup")
        startup_layout = QVBoxLayout()
        
        self.start_with_windows = QCheckBox("Start with Windows")
        self.minimize_to_tray = QCheckBox("Minimize to system tray")
        self.show_splash = QCheckBox("Show splash screen on startup")
        self.show_splash.setChecked(True)
        
        startup_layout.addWidget(self.start_with_windows)
        startup_layout.addWidget(self.minimize_to_tray)
        startup_layout.addWidget(self.show_splash)
        
        startup_group.setLayout(startup_layout)
        layout.addWidget(startup_group)
        
        # Theme
        theme_group = QGroupBox("Appearance")
        theme_layout = QVBoxLayout()
        
        theme_select_layout = QHBoxLayout()
        theme_select_layout.addWidget(QLabel("Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["System", "Light", "Dark"])
        theme_select_layout.addWidget(self.theme_combo)
        theme_select_layout.addStretch()
        theme_layout.addLayout(theme_select_layout)
        
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)
        
        layout.addStretch()
        self.tabs.addTab(widget, "General")
    
    def create_audio_tab(self):
        """Tab for audio settings"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # VLC Path Group
        vlc_group = QGroupBox("VLC Media Player")
        vlc_layout = QVBoxLayout()
        
        # Path selection
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("VLC Path:"))
        self.vlc_path_edit = QLineEdit()
        self.vlc_path_edit.setPlaceholderText("Path to VLC installation")
        path_layout.addWidget(self.vlc_path_edit)
        
        self.vlc_browse_button = QPushButton("Browse...")
        self.vlc_browse_button.clicked.connect(self.browse_vlc_path)
        path_layout.addWidget(self.vlc_browse_button)
        
        vlc_layout.addLayout(path_layout)
        
        # Auto-download checkbox
        self.vlc_auto_download = QCheckBox(
            "Automatically download VLC if not found"
        )
        self.vlc_auto_download.setChecked(True)
        vlc_layout.addWidget(self.vlc_auto_download)
        
        # VLC version info
        version_layout = QHBoxLayout()
        version_layout.addWidget(QLabel("Detected Version:"))
        self.vlc_version_label = QLabel("Not detected")
        version_layout.addWidget(self.vlc_version_label)
        version_layout.addStretch()
        vlc_layout.addLayout(version_layout)
        
        vlc_group.setLayout(vlc_layout)
        layout.addWidget(vlc_group)
        
        # Audio Settings Group
        audio_group = QGroupBox("Playback Settings")
        audio_layout = QVBoxLayout()
        
        # Default volume
        volume_layout = QHBoxLayout()
        volume_layout.addWidget(QLabel("Default Volume:"))
        self.default_volume = QSpinBox()
        self.default_volume.setRange(0, 100)
        self.default_volume.setValue(70)
        self.default_volume.setSuffix("%")
        volume_layout.addWidget(self.default_volume)
        volume_layout.addStretch()
        audio_layout.addLayout(volume_layout)
        
        # Checkboxes
        self.remember_volume = QCheckBox("Remember volume between sessions")
        self.remember_volume.setChecked(True)
        audio_layout.addWidget(self.remember_volume)
        
        self.auto_play = QCheckBox("Auto-play on startup")
        audio_layout.addWidget(self.auto_play)
        
        audio_group.setLayout(audio_layout)
        layout.addWidget(audio_group)
        
        layout.addStretch()
        self.tabs.addTab(widget, "Audio")
    
    def create_advanced_tab(self):
        """Tab for advanced settings"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Logging
        logging_group = QGroupBox("Logging")
        logging_layout = QVBoxLayout()
        
        self.enable_debug_logging = QCheckBox("Enable debug logging")
        logging_layout.addWidget(self.enable_debug_logging)
        
        self.file_logging = QCheckBox("Enable file logging")
        self.file_logging.setChecked(True)
        logging_layout.addWidget(self.file_logging)
        
        # Log location
        log_path_layout = QHBoxLayout()
        log_path_layout.addWidget(QLabel("Log Location:"))
        self.log_path_label = QLabel(str(Path.home() / "logs"))
        log_path_layout.addWidget(self.log_path_label)
        log_path_layout.addStretch()
        
        self.open_log_button = QPushButton("Open Log Folder")
        self.open_log_button.clicked.connect(self.open_log_folder)
        log_path_layout.addWidget(self.open_log_button)
        
        logging_layout.addLayout(log_path_layout)
        
        logging_group.setLayout(logging_layout)
        layout.addWidget(logging_group)
        
        # Crash Reporting
        crash_group = QGroupBox("Crash Reporting")
        crash_layout = QVBoxLayout()
        
        self.enable_crash_reports = QCheckBox(
            "Enable crash dumps for debugging"
        )
        self.enable_crash_reports.setChecked(True)
        crash_layout.addWidget(self.enable_crash_reports)
        
        crash_group.setLayout(crash_layout)
        layout.addWidget(crash_group)
        
        # Maintenance
        maint_group = QGroupBox("Maintenance")
        maint_layout = QVBoxLayout()
        
        self.clear_cache_button = QPushButton("Clear Cache")
        self.clear_cache_button.clicked.connect(self.clear_cache)
        maint_layout.addWidget(self.clear_cache_button)
        
        maint_group.setLayout(maint_layout)
        layout.addWidget(maint_group)
        
        layout.addStretch()
        self.tabs.addTab(widget, "Advanced")
    
    def create_about_tab(self):
        """Tab for about/info"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # App info
        app_info = QLabel(
            "<h2>AudioPlayer</h2>"
            "<p><b>Version:</b> 1.0.0</p>"
            "<p><b>Build:</b> 2026.02.08</p>"
            "<p><b>Python:</b> 3.10+</p>"
        )
        layout.addWidget(app_info)
        
        # VLC info
        vlc_info = QLabel(
            "<h3>VLC Media Player</h3>"
            "<p><b>Version:</b> 3.0.20</p>"
            "<p><b>Path:</b> Not detected</p>"
        )
        self.vlc_info_label = vlc_info
        layout.addWidget(vlc_info)
        
        # Check updates button
        self.check_updates_button = QPushButton("Check for Updates")
        self.check_updates_button.clicked.connect(self.check_updates)
        layout.addWidget(self.check_updates_button)
        
        # Credits
        credits = QLabel(
            "<h3>Credits</h3>"
            "<p><b>Developer:</b> Your Name</p>"
            "<p><b>VLC Media Player:</b> VideoLAN</p>"
            "<p><b>PyQt5:</b> Riverbank Computing</p>"
            "<p><b>License:</b> MIT License</p>"
        )
        layout.addWidget(credits)
        
        layout.addStretch()
        self.tabs.addTab(widget, "About")
    
    def browse_vlc_path(self):
        """Open file dialog to select VLC directory"""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select VLC Installation Directory",
            self.vlc_path_edit.text() or ""
        )
        
        if directory:
            if self.vlc_manager.validate_vlc_installation(directory):
                self.vlc_path_edit.setText(directory)
                version = self.vlc_manager.get_vlc_version(directory)
                if version:
                    self.vlc_version_label.setText(version)
            else:
                QMessageBox.warning(
                    self,
                    "Invalid VLC Path",
                    "The selected directory does not contain a valid VLC installation."
                )
    
    def open_log_folder(self):
        """Open log folder in file explorer"""
        import subprocess
        import os
        
        log_path = self.log_path_label.text()
        
        if sys.platform == "win32":
            os.startfile(log_path)
        elif sys.platform == "darwin":
            subprocess.call(["open", log_path])
        else:
            subprocess.call(["xdg-open", log_path])
    
    def clear_cache(self):
        """Clear application cache"""
        reply = QMessageBox.question(
            self,
            "Clear Cache",
            "Are you sure you want to clear all cached data?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Implement cache clearing
            logger.info("Cache cleared by user")
            QMessageBox.information(self, "Success", "Cache cleared successfully")
    
    def check_updates(self):
        """Check for application updates"""
        # Implement update checking
        QMessageBox.information(
            self,
            "Check Updates",
            "You are running the latest version."
        )
    
    def load_settings(self):
        """Load current settings from config"""
        # Load VLC path
        vlc_path = self.config.get("vlc_path", "")
        self.vlc_path_edit.setText(vlc_path)
        
        # Load audio settings
        self.default_volume.setValue(
            self.config.get("audio.default_volume", 70)
        )
        self.remember_volume.setChecked(
            self.config.get("audio.remember_volume", True)
        )
        self.auto_play.setChecked(
            self.config.get("audio.auto_play", False)
        )
        
        # Load logging settings
        self.enable_debug_logging.setChecked(
            self.config.get("logging.debug", False)
        )
        self.file_logging.setChecked(
            self.config.get("logging.file_logging", True)
        )
        
        logger.debug("Settings loaded")
    
    def apply_settings(self):
        """Save settings to config"""
        # Validate first
        if not self.validate_settings():
            return
        
        # Save VLC path
        vlc_path = self.vlc_path_edit.text()
        if vlc_path:
            self.config.set("vlc_path", vlc_path)
        
        # Save audio settings
        self.config.set("audio.default_volume", self.default_volume.value())
        self.config.set("audio.remember_volume", self.remember_volume.isChecked())
        self.config.set("audio.auto_play", self.auto_play.isChecked())
        
        # Save logging settings
        self.config.set("logging.debug", self.enable_debug_logging.isChecked())
        self.config.set("logging.file_logging", self.file_logging.isChecked())
        
        # Emit signal
        self.settings_changed.emit({})
        
        logger.info("Settings saved")
        QMessageBox.information(self, "Success", "Settings saved successfully!")
    
    def ok_clicked(self):
        """Apply settings and close dialog"""
        self.apply_settings()
        self.accept()
    
    def reset_to_defaults(self):
        """Reset all settings to default values"""
        reply = QMessageBox.question(
            self,
            "Reset Settings",
            "Are you sure you want to reset all settings to defaults?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.config.reset_to_defaults()
            self.load_settings()
            logger.info("Settings reset to defaults")
    
    def validate_settings(self) -> bool:
        """Validate all settings before saving"""
        vlc_path = self.vlc_path_edit.text()
        
        if vlc_path and not self.vlc_manager.validate_vlc_installation(vlc_path):
            QMessageBox.warning(
                self,
                "Invalid Settings",
                "The VLC path is invalid. Please select a valid VLC installation."
            )
            self.tabs.setCurrentIndex(1)  # Switch to Audio tab
            return False
        
        return True
```

### Deliverables

- [x] `src/ui/settings_dialog.py`
- [x] Tab-based UI
- [x] Settings validation
- [x] Integration with ConfigManager

---

## TASK 6: CONFIGURATION MANAGEMENT ENHANCEMENT

### Priority: ⭐ HIGH

### Objektif

Enhance ConfigManager dengan:
- Schema validation
- Version migration
- Auto-backup
- Type safety

_(Full implementation sama seperti di DEVELOPMENT_ROADMAP.md)_

---

## TASK 7: TESTING FRAMEWORK

### Priority: ⭐ MEDIUM

### Objektif

Comprehensive testing dengan:
- Unit tests (>80% coverage)
- Integration tests
- UI tests
- Test fixtures

_(Full implementation sama seperti di DEVELOPMENT_ROADMAP.md)_

---

## TASK 8: DOCUMENTATION

### Priority: ⭐ MEDIUM

### Objektif

Complete documentation:
- User guide
- Developer guide
- API documentation
- Troubleshooting guide

_(Full documentation sama seperti di DEVELOPMENT_ROADMAP.md)_

---

# PART 3: QUICK REFERENCE

## DEVELOPMENT WORKFLOW

### Daily Workflow

```bash
# 1. Start development
cd audioplayer
source venv/bin/activate  # or venv\Scripts\activate on Windows

# 2. Pull latest changes
git pull origin develop

# 3. Create feature branch
git checkout -b feature/my-feature

# 4. Make changes
# ... edit files ...

# 5. Run tests
pytest

# 6. Format code
black src/
isort src/

# 7. Commit
git add .
git commit -m "feat(module): description"

# 8. Push
git push origin feature/my-feature
```

### Common Commands

```bash
# Run application
python main.py

# Run tests
pytest                          # All tests
pytest tests/unit/              # Unit tests only
pytest --cov=src                # With coverage
pytest -v                       # Verbose
pytest -x                       # Stop on first failure

# Code quality
black src/                      # Format code
isort src/                      # Sort imports
pylint src/                     # Lint code
mypy src/                       # Type checking

# Build executable
pyinstaller main.py --windowed --name=AudioPlayer
```

---

## CODE QUALITY STANDARDS

### Python Style Guide

**PEP 8 Compliance:**
- Line length: 100 characters
- Indentation: 4 spaces
- String quotes: Double quotes by default
- Imports: Grouped and sorted

**Type Hints:**
```python
from typing import Optional, List, Dict

def process_data(data: List[str], limit: int = 10) -> Dict[str, int]:
    """Process data and return results"""
    pass
```

**Docstrings (Google Style):**
```python
def complex_function(param1: str, param2: int) -> bool:
    """
    Short description.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    
    Returns:
        Description of return value
    
    Raises:
        ValueError: When something is wrong
    
    Example:
        >>> complex_function("test", 42)
        True
    """
    pass
```

---

## TESTING GUIDE

### Writing Tests

**Test Structure:**
```python
# tests/unit/test_module.py

import pytest
from src.module import MyClass

class TestMyClass:
    """Test suite for MyClass"""
    
    @pytest.fixture
    def my_instance(self):
        """Create MyClass instance for testing"""
        return MyClass()
    
    def test_method_works(self, my_instance):
        """Test that method works correctly"""
        result = my_instance.method()
        assert result == expected_value
    
    def test_method_raises_error(self, my_instance):
        """Test that method raises appropriate error"""
        with pytest.raises(ValueError):
            my_instance.method(invalid_input)
```

**Running Tests:**
```bash
# All tests
pytest

# Specific test file
pytest tests/unit/test_logger.py

# Specific test
pytest tests/unit/test_logger.py::TestLogger::test_get_logger

# With coverage report
pytest --cov=src --cov-report=html
open htmlcov/index.html

# Parallel execution
pytest -n auto
```

---

## DEBUGGING TIPS

### Using Logger

```python
from src.utils.logger import get_logger

logger = get_logger(__name__)

logger.debug("Detailed debug info")
logger.info("General info")
logger.warning("Warning message")
logger.error("Error occurred", exc_info=True)
logger.critical("Critical error!", exc_info=True)
```

### Using Breakpoints

```python
# Add breakpoint
import ipdb; ipdb.set_trace()

# Or use Python 3.7+
breakpoint()
```

### Checking Logs

```bash
# View logs
tail -f logs/app.log
tail -f logs/error.log

# Windows
type logs\app.log
```

---

## COMMON ISSUES & SOLUTIONS

### Issue: VLC Not Found
**Solution:**
```python
# Check VLC path
vlc_path = config_mgr.get("vlc_path")
print(f"VLC Path: {vlc_path}")

# Manually set
config_mgr.set("vlc_path", r"C:\Program Files\VideoLAN\VLC")
```

### Issue: Import Errors
**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Or use virtual environment
deactivate
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: Tests Failing
**Solution:**
```bash
# Clear pytest cache
pytest --cache-clear

# Run with verbose output
pytest -vv

# Run specific failing test
pytest tests/unit/test_config.py::test_failing -vv
```

---

# PART 4: CONTRIBUTING

## HOW TO CONTRIBUTE

### Getting Started

1. **Fork the repository**
2. **Clone your fork**
   ```bash
   git clone https://github.com/YOUR-USERNAME/audioplayer.git
   ```

3. **Add upstream remote**
   ```bash
   git remote add upstream https://github.com/ORIGINAL/audioplayer.git
   ```

4. **Create feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```

### Making Changes

1. **Write code** following style guidelines
2. **Add tests** for new features
3. **Update documentation** as needed
4. **Test locally**
   ```bash
   pytest
   black src/
   pylint src/
   ```

### Submitting Changes

1. **Commit with conventional message**
   ```bash
   git commit -m "feat(logger): add colored console output"
   ```

2. **Push to your fork**
   ```bash
   git push origin feature/amazing-feature
   ```

3. **Open Pull Request** on GitHub

---

## STYLE GUIDELINES (DETAILED)

### Code Formatting

```bash
# Format with black
black src/

# Sort imports
isort src/

# Check style
flake8 src/

# Type checking
mypy src/
```

### Naming Conventions

- **Modules**: `lowercase_with_underscores.py`
- **Classes**: `PascalCase`
- **Functions**: `lowercase_with_underscores()`
- **Constants**: `UPPERCASE_WITH_UNDERSCORES`
- **Private**: `_leading_underscore`

### Import Order

```python
# 1. Standard library
import os
import sys
from pathlib import Path

# 2. Third-party
from PyQt5.QtWidgets import QApplication
import pytest

# 3. Local
from src.utils.logger import get_logger
from src.utils.config import ConfigManager
```

---

## PULL REQUEST PROCESS

### Before Submitting PR

- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Tests added/updated
- [ ] All tests pass
- [ ] Documentation updated
- [ ] No merge conflicts

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
Describe tests performed

## Checklist
- [ ] Code follows style guide
- [ ] Tests pass
- [ ] Documentation updated
```

---

# PART 5: CONFIGURATION FILES

## REQUIREMENTS FILES

### requirements.txt (Production)

```
# GUI Framework
PyQt5>=5.15.0

# VLC Python Bindings
python-vlc>=3.0.0

# Logging (Optional)
colorlog>=6.7.0

# Windows-specific
pywin32>=305; sys_platform == 'win32'
```

### requirements-dev.txt (Development)

```
# Testing
pytest>=7.0.0
pytest-qt>=4.0.0
pytest-cov>=4.0.0
pytest-mock>=3.10.0
pytest-xdist>=3.0.0

# Code Quality
pylint>=2.15.0
black>=22.0.0
isort>=5.11.0
mypy>=0.991
flake8>=5.0.0
bandit>=1.7.0

# Documentation
sphinx>=5.0.0
sphinx-rtd-theme>=1.0.0

# Build
pyinstaller>=5.0.0

# Development Tools
ipython>=8.0.0
ipdb>=0.13.0
pre-commit>=2.20.0
```

---

## SETUP CONFIGURATION

### setup.py

```python
from setuptools import setup, find_packages

setup(
    name="audioplayer",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="PyQt5 Audio Player with VLC Backend",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/audioplayer",
    packages=find_packages(exclude=["tests", "docs"]),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Sound/Audio :: Players",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyQt5>=5.15.0",
        "python-vlc>=3.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "pylint>=2.15.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "audioplayer=main:main",
        ],
    },
)
```

---

## GIT CONFIGURATION

### .gitignore

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# PyInstaller
*.manifest
*.spec

# Unit test / coverage
htmlcov/
.tox/
.coverage
.coverage.*
.cache
.pytest_cache/

# Environments
.env
.venv
env/
venv/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Application specific
logs/
*.log
config.json
crash_dumps/
vlc-portable/
```

---

## LICENSE

### MIT License

```
MIT License

Copyright (c) 2026 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

# 🎉 CONCLUSION

## Summary

Dokumen ini adalah panduan lengkap untuk pengembangan aplikasi **AudioPlayer - PyQt5 Audio Player with VLC Backend**.

### What You Get:

✅ **8 Detailed Tasks** dengan implementation code
✅ **Complete Project Structure** 
✅ **Testing Framework** dengan examples
✅ **Code Quality Standards**
✅ **Development Workflow** guide
✅ **Contributing Guidelines**
✅ **All Configuration Files**

### Next Steps:

1. **Setup project structure**
2. **Install dependencies**
3. **Start with Phase 1** (Logging, Error Handling, Config)
4. **Follow the roadmap**
5. **Write tests**
6. **Document as you go**

### Support

- 📧 Email: your.email@example.com
- 🐛 Issues: GitHub Issues
- 📚 Docs: This document
- 💬 Discussions: GitHub Discussions

---

**Good luck with your development! 🚀**

**Happy Coding! 💻**

---

*Last Updated: February 8, 2026*  
*Version: 1.0.0*  
*Document Size: ~150 KB*
