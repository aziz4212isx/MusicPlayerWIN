# YouTube Music Player (Audio Only)

Aplikasi desktop Windows untuk memutar musik dari YouTube tanpa video, dengan gaya klasik.

## Fitur
- **Audio Only**: Hemat bandwidth, hanya streaming audio.
- **Playlist Management**: Simpan playlist otomatis.
- **Classic Controls**: Play, Pause, Stop, Next, Prev, Volume, Seek.
- **Shuffle & Repeat**: Mode acak dan ulang.
- **History**: Menyimpan riwayat lagu yang diputar.
- **Dark Theme**: Tampilan modern dan nyaman di mata.

## Prasyarat
1. **Python 3.8+**
2. **VLC Media Player** (Harus terinstall di sistem karena aplikasi menggunakan `libvlc`).
   - Download: https://www.videolan.org/vlc/

## Cara Menjalankan (Source Code)
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan aplikasi:
   ```bash
   python main.py
   ```

## Cara Membuat EXE (Standalone)
Untuk membuat file executable (.exe) agar bisa dijalankan di komputer lain tanpa Python:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Jalankan perintah build:
   ```bash
   pyinstaller --noconfirm --onefile --windowed --name "YouTubeMusicPlayer" --add-data "src;src" main.py
   ```
   *Note: Jika menggunakan `python-vlc`, pastikan target komputer memiliki VLC terinstall atau Anda perlu mem-bundle `libvlc.dll` dan `plugins` folder VLC ke dalam aplikasi.*

## Struktur Project
- `main.py`: Entry point.
- `src/core`: Logika pemutar musik (VLC) dan YouTube (yt-dlp).
- `src/ui`: Tampilan antarmuka (PyQt5).
- `src/database`: Penyimpanan data (SQLite).
