import json
import os

class ConfigManager:
    def __init__(self, config_file=None):
        app_dir = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), "COBA_MUSIC")
        try:
            os.makedirs(app_dir, exist_ok=True)
        except Exception:
            pass
        self.config_file = config_file or os.path.join(app_dir, "config.json")
        self.config = {
            "vlc_path": "",
            "theme": "purple",
            "theme_mode": "dark",
            "bg_style": "gradient",
            "ffmpeg_location": "",
            "auto_accent": True,
            "auto_mode": True,
            "audio_output": "",
            "audio_device_id": "",
            "volume": 70,
            "seek_step_sec": 10,
            "download_path": os.path.join(os.path.expanduser("~"), "Music", "YT_Downloads"),
            "log_level": "INFO",
            "crash_reporting": True,
            "last_playlist": []
        }
        self.load_config()

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    saved_config = json.load(f)
                    self.config.update(saved_config)
            except Exception as e:
                print(f"Error loading config: {e}")

    def save_config(self):
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")

    def get(self, key, default=None):
        return self.config.get(key, default)

    def set(self, key, value):
        self.config[key] = value
        self.save_config()

    def reset_to_defaults(self):
        self.config = {
            "vlc_path": "",
            "theme": "purple",
            "theme_mode": "dark",
            "bg_style": "gradient",
            "ffmpeg_location": "",
            "auto_accent": True,
            "auto_mode": True,
            "audio_output": "",
            "audio_device_id": "",
            "volume": 70,
            "seek_step_sec": 10,
            "download_path": os.path.join(os.path.expanduser("~"), "Music", "YT_Downloads"),
            "log_level": "INFO",
            "crash_reporting": True,
            "last_playlist": []
        }
        self.save_config()
