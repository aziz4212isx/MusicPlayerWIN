import sqlite3
import datetime
import os

class DatabaseManager:
    def __init__(self, db_path="music_player.db"):
        # Ensure database is in the same directory as main.py or user data folder
        # For simplicity, using relative path or creating in current dir
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Playlist Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS playlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT,
                title TEXT,
                url TEXT,
                duration INTEGER,
                uploader TEXT,
                thumbnail TEXT,
                sort_order INTEGER
            )
        ''')

        # History Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT,
                title TEXT,
                url TEXT,
                played_at TIMESTAMP,
                duration INTEGER DEFAULT 0,
                uploader TEXT DEFAULT ''
            )
        ''')
        
        # Migrate History Table (Add columns if missing)
        try:
            cursor.execute('ALTER TABLE history ADD COLUMN duration INTEGER DEFAULT 0')
        except sqlite3.OperationalError:
            pass
        try:
            cursor.execute('ALTER TABLE history ADD COLUMN uploader TEXT DEFAULT ""')
        except sqlite3.OperationalError:
            pass
        try:
            cursor.execute('ALTER TABLE history ADD COLUMN thumbnail TEXT DEFAULT ""')
        except sqlite3.OperationalError:
            pass

        # Favorites Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT,
                title TEXT,
                url TEXT,
                thumbnail TEXT,
                added_at TIMESTAMP,
                duration INTEGER DEFAULT 0,
                uploader TEXT DEFAULT ''
            )
        ''')
        
        # Migrate Favorites Table (Add columns if missing)
        try:
            cursor.execute('ALTER TABLE favorites ADD COLUMN duration INTEGER DEFAULT 0')
        except sqlite3.OperationalError:
            pass
        try:
            cursor.execute('ALTER TABLE favorites ADD COLUMN uploader TEXT DEFAULT ""')
        except sqlite3.OperationalError:
            pass
        
        conn.commit()
        conn.close()

    def add_to_playlist(self, video_info):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get max sort_order
        cursor.execute('SELECT MAX(sort_order) FROM playlist')
        result = cursor.fetchone()
        max_order = result[0] if result[0] is not None else 0
        
        cursor.execute('''
            INSERT INTO playlist (video_id, title, url, duration, uploader, thumbnail, sort_order)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            video_info.get('id'),
            video_info.get('title'),
            video_info.get('webpage_url'), # Store original URL, not the temporary stream URL
            video_info.get('duration'),
            video_info.get('uploader'),
            video_info.get('thumbnail'),
            max_order + 1
        ))
        
        conn.commit()
        conn.close()

    def get_playlist(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM playlist ORDER BY sort_order ASC')
        items = cursor.fetchall()
        conn.close()
        
        playlist = []
        for item in items:
            playlist.append({
                'db_id': item[0],
                'id': item[1],
                'title': item[2],
                'webpage_url': item[3],
                'duration': item[4],
                'uploader': item[5],
                'thumbnail': item[6]
            })
        return playlist

    def set_playlist_order(self, db_ids_in_order):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            for sort_order, db_id in enumerate(db_ids_in_order, start=1):
                cursor.execute(
                    'UPDATE playlist SET sort_order = ? WHERE id = ?',
                    (sort_order, db_id)
                )
            conn.commit()
        finally:
            conn.close()

    def clear_playlist(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM playlist')
        conn.commit()
        conn.close()

    def remove_from_playlist(self, db_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM playlist WHERE id = ?', (db_id,))
        conn.commit()
        conn.close()

    def add_to_history(self, video_info):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO history (video_id, title, url, played_at, duration, uploader, thumbnail)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            video_info.get('id'),
            video_info.get('title'),
            video_info.get('webpage_url'),
            datetime.datetime.now(),
            video_info.get('duration', 0),
            video_info.get('uploader', 'Unknown'),
            video_info.get('thumbnail', '')
        ))
        conn.commit()
        conn.close()

    def get_history(self, limit=50):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM history ORDER BY played_at DESC LIMIT ?', (limit,))
        items = cursor.fetchall()
        conn.close()
        
        history = []
        for item in items:
            # id, video_id, title, url, played_at, duration, uploader, thumbnail
            
            # Check tuple length to be safe if migration failed silently or race condition
            duration = 0
            uploader = "Unknown"
            thumbnail = None
            
            # We need to handle different schema versions if we just added columns
            # The columns are appended.
            # Original: 5 columns (id, video_id, title, url, played_at)
            # + duration, uploader = 7
            # + thumbnail = 8
            
            if len(item) >= 7:
                duration = item[5]
                uploader = item[6]
            
            if len(item) >= 8:
                thumbnail = item[7]
            
            history.append({
                'id': item[1],
                'title': item[2],
                'webpage_url': item[3],
                'played_at': item[4],
                'duration': duration,
                'uploader': uploader,
                'thumbnail': thumbnail
            })
        return history

    # ==================== FAVORITES ====================

    def add_favorite(self, video_info):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if already exists
        cursor.execute('SELECT id FROM favorites WHERE video_id = ?', (video_info.get('id'),))
        if cursor.fetchone():
            conn.close()
            return False
            
        cursor.execute('''
            INSERT INTO favorites (video_id, title, url, thumbnail, added_at, duration, uploader)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            video_info.get('id'),
            video_info.get('title'),
            video_info.get('webpage_url'),
            video_info.get('thumbnail'),
            datetime.datetime.now(),
            video_info.get('duration', 0),
            video_info.get('uploader', 'Unknown')
        ))
        conn.commit()
        conn.close()
        return True

    def remove_favorite(self, video_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM favorites WHERE video_id = ?', (video_id,))
        conn.commit()
        conn.close()

    def is_favorite(self, video_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM favorites WHERE video_id = ?', (video_id,))
        result = cursor.fetchone()
        conn.close()
        return result is not None

    def get_favorites(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM favorites ORDER BY added_at DESC')
        items = cursor.fetchall()
        conn.close()
        
        favorites = []
        for item in items:
            # id, video_id, title, url, thumbnail, added_at, duration, uploader
            duration = 0
            uploader = "Favorite"
            
            if len(item) >= 8:
                duration = item[6]
                uploader = item[7]
            
            favorites.append({
                'db_id': item[0],
                'id': item[1],
                'title': item[2],
                'webpage_url': item[3],
                'thumbnail': item[4],
                'uploader': uploader, 
                'duration': duration
            })
        return favorites
