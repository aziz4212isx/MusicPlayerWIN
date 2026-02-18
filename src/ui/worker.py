from PyQt5.QtCore import QThread, pyqtSignal
from src.core.youtube_handler import YouTubeHandler

class YouTubeWorker(QThread):
    finished = pyqtSignal(list) # Now emits a list of dicts
    error = pyqtSignal(str)

    def __init__(self, query):
        super().__init__()
        self.query = query
        self.handler = YouTubeHandler()

    def run(self):
        try:
            # search_video now returns a list
            results = self.handler.search_video(self.query)
            if results and len(results) > 0:
                self.finished.emit(results)
            else:
                self.error.emit("Video/Playlist not found.")
        except Exception as e:
            self.error.emit(str(e))

class DownloadWorker(QThread):
    finished = pyqtSignal(bool)
    error = pyqtSignal(str)

    def __init__(self, url, output_path):
        super().__init__()
        self.url = url
        self.output_path = output_path
        self.handler = YouTubeHandler()

    def run(self):
        try:
            success = self.handler.download_audio(self.url, self.output_path)
            if success:
                self.finished.emit(True)
            else:
                self.error.emit("Download failed.")
        except Exception as e:
            self.error.emit(str(e))

class StreamUrlWorker(QThread):
    """
    Fetches the fresh stream URL just before playing, 
    because stream URLs can expire.
    """
    finished = pyqtSignal(str, str) # video_id, stream_url
    error = pyqtSignal(str)

    def __init__(self, video_url, video_id):
        super().__init__()
        self.video_url = video_url
        self.video_id = video_id
        self.handler = YouTubeHandler()

    def run(self):
        try:
            # Re-extract info to get fresh URL
            # Optimally we would cache this but for now let's be safe
            info = self.handler.get_video_info(self.video_url)
            if info and info.get('url'):
                self.finished.emit(self.video_id, info['url'])
            else:
                self.error.emit("Could not generate stream URL")
        except Exception as e:
            self.error.emit(str(e))
