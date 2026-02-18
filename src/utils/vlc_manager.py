import os
import sys
import hashlib
import zipfile
import urllib.request
import shutil
import re
from pathlib import Path
from typing import Optional, Callable, Tuple, List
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
        "3.0.20": "366810a905837136006e8b23f8541e2333b0069695d862e3e57922d4f24c3293" 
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
                str(Path(os.getenv("LOCALAPPDATA", "")) / "Programs" / "VLC"),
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
