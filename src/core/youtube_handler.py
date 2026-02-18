import yt_dlp
import logging
import os
import shutil
import re
import requests
from bs4 import BeautifulSoup
from src.utils.config import ConfigManager

class YouTubeHandler:
    def __init__(self):
        self.config = ConfigManager()
        self.ffmpeg_location = self._resolve_ffmpeg_location()
        self.ydl_opts = {
            'format': 'bestaudio/best',
            'noplaylist': True,
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,  # We only want the URL
            'force_generic_extractor': False,
        }
        if self.ffmpeg_location:
            self.ydl_opts['ffmpeg_location'] = self.ffmpeg_location
            self.ydl_opts['prefer_ffmpeg'] = True

    def _resolve_ffmpeg_location(self):
        loc = self.config.get("ffmpeg_location", "") or ""
        if loc and os.path.exists(loc):
            return loc
        which_ffmpeg = shutil.which("ffmpeg")
        if which_ffmpeg:
            return os.path.dirname(which_ffmpeg)
        return ""

    def get_video_info(self, url):
        """
        Extracts audio URL and metadata from a YouTube link.
        """
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                return {
                    'title': info.get('title', 'Unknown Title'),
                    'duration': info.get('duration', 0),
                    'uploader': info.get('uploader', 'Unknown Artist'),
                    'thumbnail': info.get('thumbnail', None),
                    'url': info.get('url', None),  # Direct stream URL
                    'webpage_url': info.get('webpage_url', url),
                    'id': info.get('id', '')
                }
        except Exception as e:
            logging.error(f"Error extracting video info: {e}")
            return None

    def search_video(self, query):
        """
        Searches for a video and returns result(s).
        Handles both direct URLs (single/playlist) and search queries.
        Returns a LIST of info dicts.
        """
        search_opts = self.ydl_opts.copy()
        search_opts['noplaylist'] = False # Allow playlist processing
        search_opts['default_search'] = 'ytsearch1'
        search_opts['extract_flat'] = 'in_playlist' # Force flat extraction for playlists, but resolve searches
        # search_opts['playlistend'] = 100   # REMOVED LIMIT: With extract_flat, loading is fast enough
        search_opts['ignoreerrors'] = True # Continue if some videos are unavailable
        search_opts['quiet'] = True
        
        results = []
        
        try:
            with yt_dlp.YoutubeDL(search_opts) as ydl:
                info = ydl.extract_info(query, download=False)
                
                if info is None:
                    logging.warning(f"No info returned for query: {query}")
                    # Attempt Fallback for Mix Playlists (RD...)
                    # Example: list=RDivZOeCbKPFM -> video ivZOeCbKPFM
                    fallback_id = None
                    if "list=RD" in query:
                        match = re.search(r'list=RD([a-zA-Z0-9_-]{11})', query)
                        if match:
                            fallback_id = match.group(1)
                    
                    if fallback_id:
                        logging.info(f"Fallback: Trying to play seed video {fallback_id} from invalid Mix")
                        fallback_url = f"https://www.youtube.com/watch?v={fallback_id}"
                        # Recursive call (or just extract)
                    # We use extract_info directly to avoid infinite loop if something is weird
                    return self.search_video(fallback_url)
                    
                    return []

            if 'entries' in info:
                # It's a playlist or search result
                # Use a loop with limit check just in case playlistend didn't catch it
                count = 0
                entries_list = list(info['entries']) # Ensure it's a list

                for entry in entries_list:
                    if entry:
                        # If extract_flat is True, entry might lack some fields, fill defaults
                        if 'webpage_url' not in entry and 'url' in entry:
                            # Ensure it's a full URL
                            if entry['url'].startswith('http'):
                                entry['webpage_url'] = entry['url']
                            else:
                                entry['webpage_url'] = f"https://www.youtube.com/watch?v={entry['url']}"
                        
                        # Ensure title exists
                        if 'title' not in entry:
                            entry['title'] = f"Track {count + 1}"

                        # Ensure thumbnail exists (extract from thumbnails list if needed)
                        if 'thumbnail' not in entry and 'thumbnails' in entry and entry['thumbnails']:
                            try:
                                # Try to get the last one (usually highest quality)
                                entry['thumbnail'] = entry['thumbnails'][-1].get('url')
                            except:
                                pass

                        results.append(entry)
                        count += 1
                        # REMOVED LIMIT: if count >= 100: break
            else:
                # It's a single video
                results.append(info)
                
            return results
        except Exception as e:
            error_msg = str(e)
            logging.error(f"Error searching video: {error_msg}")
            
            # Fallback for "Playlist does not exist" on Mixes (RD...)
            # yt-dlp raises DownloadError when playlist is missing or redirected
            if ("does not exist" in error_msg or "redirected" in error_msg) and "list=RD" in query:
                match = re.search(r'list=RD([a-zA-Z0-9_-]{11})', query)
                if match:
                    fallback_id = match.group(1)
                    logging.info(f"Exception Fallback: Trying to play seed video {fallback_id} from invalid Mix")
                    # Recursive call with just the video ID
                    return self.search_video(f"https://www.youtube.com/watch?v={fallback_id}")

            return []

    def download_audio(self, url, output_path):
        """
        Downloads audio as MP3 to the specified path.
        """
        download_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            }],
            'outtmpl': f'{output_path}/%(title)s.%(ext)s',
            'quiet': False,
        }
        if self.ffmpeg_location:
            download_opts['ffmpeg_location'] = self.ffmpeg_location
            download_opts['prefer_ffmpeg'] = True
        
        try:
            with yt_dlp.YoutubeDL(download_opts) as ydl:
                ydl.download([url])
            return True
        except Exception as e:
            logging.error(f"Download Error: {e}")
            return False
