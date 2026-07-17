import logging
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from config import (
    SPOTIFY_CLIENT_ID,
    SPOTIFY_CLIENT_SECRET,
    SPOTIFY_REDIRECT_URI
)

# Silence spotipy logger to prevent verbose console warnings on API errors (like 403 Forbidden)
logging.getLogger("spotipy").setLevel(logging.CRITICAL)


class SpotifyModule:
    """Controls Spotify playback, playlist loading, and queries currently playing metadata."""

    def __init__(self):
        self.sp = None
        if SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET:
            try:
                self.sp = spotipy.Spotify(
                    auth_manager=SpotifyOAuth(
                        client_id=SPOTIFY_CLIENT_ID,
                        client_secret=SPOTIFY_CLIENT_SECRET,
                        redirect_uri=SPOTIFY_REDIRECT_URI,
                        scope=(
                            "user-read-playback-state "
                            "user-modify-playback-state "
                            "user-read-currently-playing "
                            "playlist-read-private "
                            "user-library-read"
                        )
                    )
                )
            except Exception as e:
                print(f"Failed to initialize Spotify Client: {e}")

    def _handle_exception(self, e, action: str) -> str:
        err_msg = str(e)
        if "Active premium subscription required" in err_msg or (hasattr(e, "http_status") and e.http_status == 403):
            return f"Failed to {action}: Spotify Premium is required for playback actions."
        return f"Failed to {action}: {e}"

    def get_device(self) -> str:
        """Finds active Spotify player device or falls back to first available."""
        if not self.sp:
            return None
        try:
            devices = self.sp.devices()["devices"]
            if not devices:
                return None
            for device in devices:
                if device["is_active"]:
                    return device["id"]
            return devices[0]["id"]
        except Exception:
            return None

    def play_song(self, song: str) -> str:
        """Searches for a song and starts playback on active device."""
        if not self.sp:
            return "Spotify client not configured. Set credentials in environment."
            
        try:
            results = self.sp.search(q=song, type="track", limit=1)
            tracks = results["tracks"]["items"]
            if not tracks:
                return f"Song '{song}' not found."

            uri = tracks[0]["uri"]
            device = self.get_device()
            if device is None:
                return "Please open Spotify Desktop first."

            self.sp.transfer_playback(device_id=device, force_play=False)
            self.sp.start_playback(device_id=device, uris=[uri])
            return f"Playing {tracks[0]['name']} by {tracks[0]['artists'][0]['name']}."
        except Exception as e:
            return self._handle_exception(e, "play song")

    def pause(self) -> str:
        """Pauses Spotify playback."""
        if not self.sp:
            return "Spotify unconfigured."
        try:
            self.sp.pause_playback()
            return "Music paused."
        except Exception as e:
            return self._handle_exception(e, "pause playback")

    def resume(self) -> str:
        """Resumes Spotify playback."""
        if not self.sp:
            return "Spotify unconfigured."
        try:
            self.sp.start_playback()
            return "Music resumed."
        except Exception as e:
            return self._handle_exception(e, "resume playback")

    def next_track(self) -> str:
        """Skips to next track."""
        if not self.sp:
            return "Spotify unconfigured."
        try:
            self.sp.next_track()
            return "Playing next track."
        except Exception as e:
            return self._handle_exception(e, "skip track")

    def previous_track(self) -> str:
        """Skips back to previous track."""
        if not self.sp:
            return "Spotify unconfigured."
        try:
            self.sp.previous_track()
            return "Playing previous track."
        except Exception as e:
            return self._handle_exception(e, "go to previous track")

    def set_volume(self, volume: int) -> str:
        """Sets Spotify player volume percentage (0 to 100)."""
        if not self.sp:
            return "Spotify unconfigured."
        try:
            val = max(0, min(100, int(volume)))
            self.sp.volume(val)
            return f"Volume set to {val}%."
        except Exception as e:
            return self._handle_exception(e, "adjust volume")

    def set_shuffle(self, state: bool) -> str:
        """Toggles shuffle mode."""
        if not self.sp:
            return "Spotify unconfigured."
        try:
            self.sp.shuffle(state)
            return f"Shuffle set to {state}."
        except Exception as e:
            return self._handle_exception(e, "toggle shuffle")

    def set_repeat(self, state: str) -> str:
        """Sets repeat state: 'track', 'context', or 'off'."""
        if not self.sp:
            return "Spotify unconfigured."
        try:
            state = state.lower().strip()
            if state not in ["track", "context", "off"]:
                state = "off"
            self.sp.repeat(state)
            return f"Repeat mode set to '{state}'."
        except Exception as e:
            return self._handle_exception(e, "adjust repeat")

    def get_liked_songs(self, limit: int = 5) -> str:
        """Lists user's top liked tracks."""
        if not self.sp:
            return "Spotify unconfigured."
        try:
            results = self.sp.current_user_saved_tracks(limit=limit)
            items = results.get("items", [])
            if not items:
                return "No liked songs found."
            lines = []
            for idx, item in enumerate(items, 1):
                track = item["track"]
                lines.append(f"{idx}. {track['name']} - {track['artists'][0]['name']}")
            return "🎵 Your Liked Songs:\n" + "\n".join(lines)
        except Exception as e:
            return self._handle_exception(e, "fetch liked songs")

    def get_currently_playing(self) -> dict:
        """Returns details for currently playing track for GUI panel updates."""
        if not self.sp:
            return None
        try:
            track = self.sp.currently_playing()
            if track and track.get("is_playing") and track.get("item"):
                item = track["item"]
                return {
                    "name": item["name"],
                    "artist": ", ".join(a["name"] for a in item["artists"]),
                    "album": item["album"]["name"],
                    "album_art": item["album"]["images"][0]["url"] if item["album"]["images"] else None,
                    "progress_ms": track.get("progress_ms", 0),
                    "duration_ms": item.get("duration_ms", 0),
                    "is_playing": True
                }
            return None
        except Exception as e:
            err_msg = str(e)
            if "Active premium subscription required" in err_msg or (hasattr(e, "http_status") and e.http_status == 403):
                return {"error": "Premium required", "message": err_msg}
            return None