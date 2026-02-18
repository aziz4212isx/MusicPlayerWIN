@echo off
echo ==========================================
echo Building MusicPlayer Executable
echo ==========================================

REM Create virtual environment if not exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate

REM Install requirements
echo Installing dependencies...
pip install -r requirements.txt

REM Build with PyInstaller
echo Building executable...
pyinstaller --noconfirm --onedir --windowed --clean ^
    --name "MusicPlayer" ^
    --add-data "src/assets;src/assets" ^
    --icon "src/assets/app_icon.ico" ^
    --hidden-import "src.utils.logger" ^
    --hidden-import "src.utils.error_handler" ^
    --hidden-import "src.utils.config" ^
    --hidden-import "src.utils.vlc_manager" ^
    --hidden-import "src.ui.settings_dialog" ^
    --hidden-import "src.ui.vlc_download_dialog" ^
    main.py

echo ==========================================
echo Build Complete!
echo Executable is in dist\MusicPlayer\MusicPlayer.exe
echo ==========================================
pause
