import logging
try:
    import vlc
except OSError:
    vlc = None
except ImportError:
    vlc = None

class AudioPlayer:
    def __init__(self):
        self.is_vlc_available = False
        if vlc:
            try:
                self.instance = vlc.Instance()
                self.player = self.instance.media_player_new()
                self.event_manager = self.player.event_manager()
                self.current_volume = 70
                self.player.audio_set_volume(self.current_volume)
                self.is_vlc_available = True
            except Exception as e:
                logging.error(f"VLC Init Error: {e}")
        
        if not self.is_vlc_available:
            logging.warning("VLC not available. Audio playback disabled.")
    
    def get_audio_outputs(self):
        if not self.is_vlc_available:
            return []
        outputs = []
        try:
            head = vlc.libvlc_audio_output_list_get(self.instance)
            cur = head
            while cur:
                try:
                    name = None
                    desc = None
                    for key in ("psz_name", "p_name", "name"):
                        if hasattr(cur.contents, key):
                            raw = getattr(cur.contents, key)
                            name = raw.decode("utf-8") if isinstance(raw, bytes) else raw
                            break
                    for key in ("psz_description", "p_description", "description"):
                        if hasattr(cur.contents, key):
                            raw = getattr(cur.contents, key)
                            desc = raw.decode("utf-8") if isinstance(raw, bytes) else raw
                            break
                    if name:
                        outputs.append({"name": name, "description": desc or name})
                except Exception:
                    pass
                cur = cur.contents.p_next if hasattr(cur.contents, "p_next") else None
        except Exception as e:
            logging.error(f"Audio outputs enum error: {e}")
        finally:
            try:
                if head:
                    vlc.libvlc_audio_output_list_release(head)
            except Exception:
                pass
        return outputs
    
    def get_audio_devices(self, aout_name):
        if not self.is_vlc_available or not aout_name:
            return []
        devices = []
        head = None
        # Prefer newer API: list_get with instance, then filter by aout
        try:
            # libvlc_audio_output_device_list_get requires instance and aout name
            aout_arg = aout_name.encode("utf-8") if aout_name else None
            head = vlc.libvlc_audio_output_device_list_get(self.instance, aout_arg)
            cur = head
            while cur:
                try:
                    dev = None
                    desc = None
                    aout = None
                    for key in ("psz_device", "device"):
                        if hasattr(cur.contents, key):
                            raw = getattr(cur.contents, key)
                            dev = raw.decode("utf-8") if isinstance(raw, bytes) else raw
                            break
                    for key in ("psz_description", "description"):
                        if hasattr(cur.contents, key):
                            raw = getattr(cur.contents, key)
                            desc = raw.decode("utf-8") if isinstance(raw, bytes) else raw
                            break
                    for key in ("psz_aout", "aout"):
                        if hasattr(cur.contents, key):
                            raw = getattr(cur.contents, key)
                            aout = raw.decode("utf-8") if isinstance(raw, bytes) else raw
                            break
                    if dev and ((aout_name and aout == aout_name) or not aout):
                        devices.append({"id": dev, "description": desc or dev})
                except Exception:
                    pass
                cur = cur.contents.p_next if hasattr(cur.contents, "p_next") else None
        except Exception as e_list:
            logging.warning(f"Primary audio device list error: {e_list}")
            # Fallback to older API: enum with instance and aout string
            try:
                head = vlc.libvlc_audio_output_device_enum(self.instance, aout_name.encode("utf-8"))
                cur = head
                while cur:
                    try:
                        dev = None
                        desc = None
                        for key in ("psz_device", "device"):
                            if hasattr(cur.contents, key):
                                raw = getattr(cur.contents, key)
                                dev = raw.decode("utf-8") if isinstance(raw, bytes) else raw
                                break
                        for key in ("psz_description", "description"):
                            if hasattr(cur.contents, key):
                                raw = getattr(cur.contents, key)
                                desc = raw.decode("utf-8") if isinstance(raw, bytes) else raw
                                break
                        if dev:
                            devices.append({"id": dev, "description": desc or dev})
                    except Exception:
                        pass
                    cur = cur.contents.p_next if hasattr(cur.contents, "p_next") else None
            except Exception as e_enum:
                logging.error(f"Audio devices enum error: {e_enum}")
        finally:
            try:
                if head:
                    vlc.libvlc_audio_output_device_list_release(head)
            except Exception:
                pass
        return devices
    
    def set_audio_output_device(self, aout_name, device_id):
        if not self.is_vlc_available:
            return False
        try:
            if aout_name:
                try:
                    vlc.libvlc_audio_output_set(self.instance, aout_name.encode("utf-8"))
                except Exception:
                    pass
            if device_id:
                self.player.audio_output_device_set(aout_name or None, device_id)
            return True
        except Exception as e:
            logging.error(f"Audio device set error: {e}")
            return False

    def play_media(self, media_url):
        """Plays media from a URL or local path."""
        if not self.is_vlc_available:
            return False
        try:
            media = self.instance.media_new(media_url)
            self.player.set_media(media)
            self.player.play()
            return True
        except Exception as e:
            logging.error(f"Error playing media: {e}")
            return False

    def pause(self):
        if self.is_vlc_available:
            self.player.set_pause(1)

    def resume(self):
        if self.is_vlc_available:
            self.player.set_pause(0)

    def stop(self):
        if self.is_vlc_available:
            self.player.stop()

    def toggle_play(self):
        if not self.is_vlc_available:
            return False
            
        if self.player.is_playing():
            self.pause()
            return False # Paused
        else:
            self.resume()
            return True # Playing

    def set_volume(self, volume):
        """Volume 0-100"""
        if self.is_vlc_available:
            self.current_volume = volume
            self.player.audio_set_volume(volume)

    def get_volume(self):
        if self.is_vlc_available:
            return self.player.audio_get_volume()
        return 0

    def set_position(self, position):
        """Position 0.0 to 1.0"""
        if self.is_vlc_available:
            self.player.set_position(position)

    def get_position(self):
        """Returns 0.0 to 1.0"""
        if self.is_vlc_available:
            return self.player.get_position()
        return 0.0

    def get_time(self):
        """Returns current time in ms"""
        if self.is_vlc_available:
            return self.player.get_time()
        return 0

    def set_time(self, time_ms):
        """Seek to time in ms"""
        if self.is_vlc_available:
            try:
                self.player.set_time(int(time_ms))
            except Exception as e:
                logging.error(f"Error setting time: {e}")

    def get_length(self):
        """Returns total duration in ms"""
        if self.is_vlc_available:
            return self.player.get_length()
        return 0

    def seek_relative(self, delta_ms):
        if not self.is_vlc_available:
            return
        try:
            length = self.get_length()
            current = self.get_time()
            if length <= 0:
                return
            target = max(0, min(int(length), int(current) + int(delta_ms)))
            self.set_time(target)
        except Exception as e:
            logging.error(f"Error seeking: {e}")

    def is_playing(self):
        if self.is_vlc_available:
            return self.player.is_playing()
        return False

    def get_state(self):
        """Returns the VLC player state"""
        if self.is_vlc_available:
            return self.player.get_state()
        return None

    def has_ended(self):
        """Checks if the media has reached the end."""
        if self.is_vlc_available:
            return self.player.get_state() == vlc.State.Ended
        return False

    def set_rate(self, rate):
        """Set playback speed (e.g., 1.0, 1.5)"""
        if self.is_vlc_available:
            self.player.set_rate(rate)

    # --- Equalizer Support ---
    def get_eq_presets(self):
        if not self.is_vlc_available:
            return []
        
        try:
            count = vlc.libvlc_audio_equalizer_get_preset_count()
            presets = []
            for i in range(count):
                name = vlc.libvlc_audio_equalizer_get_preset_name(i)
                if name:
                    presets.append(name.decode('utf-8'))
            return presets
        except Exception as e:
            logging.error(f"Error getting EQ presets: {e}")
            return []

    def set_eq_preset(self, index):
        if not self.is_vlc_available:
            return

        try:
            # Create a new equalizer from preset
            # Use libvlc_audio_equalizer_new_from_preset directly because 
            # vlc.AudioEqualizer(index) might interpret index as a pointer address in some bindings
            eq = vlc.libvlc_audio_equalizer_new_from_preset(index)
            if eq:
                self.player.set_equalizer(eq)
                logging.info(f"Equalizer set to preset index {index}")
                # The equalizer can be released after setting it to the player
                eq.release()
            else:
                logging.error(f"Could not create equalizer for preset {index}")
        except Exception as e:
            logging.error(f"Error setting EQ preset: {e}")

    def disable_eq(self):
        if not self.is_vlc_available:
            return
        try:
            self.player.set_equalizer(None)
        except Exception as e:
            logging.error(f"Error disabling EQ: {e}")

    def set_eq_preset_by_name(self, name):
        """Set equalizer by preset name"""
        if not self.is_vlc_available or not name:
            self.disable_eq()
            return
        
        presets = self.get_eq_presets()
        try:
            if name in presets:
                index = presets.index(name)
                self.set_eq_preset(index)
            else:
                logging.warning(f"EQ Preset '{name}' not found")
                self.disable_eq()
        except Exception as e:
            logging.error(f"Error setting EQ by name: {e}")
