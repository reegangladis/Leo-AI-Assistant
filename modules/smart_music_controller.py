import webbrowser

from modules.spotify_module import SpotifyModule


class SmartMusicController:

    def __init__(self):
        self.spotify = SpotifyModule()

    # ----------------------------
    # Check Spotify
    # ----------------------------

    def spotify_running(self):

        try:
            devices = self.spotify.sp.devices()

            return len(devices["devices"]) > 0

        except Exception:
            return False

    # ----------------------------
    # Play Song
    # ----------------------------

    def play(self, song):

        if self.spotify_running():
            return self.spotify.play_song(song)

        url = (
            "https://music.youtube.com/search?q="
            + song.replace(" ", "+")
        )

        webbrowser.open(url)

        return "Spotify not available. Opening YouTube Music."

    # ----------------------------
    # Pause
    # ----------------------------

    def pause(self):

        if self.spotify_running():
            return self.spotify.pause()

        return "Spotify is not running."

    # ----------------------------
    # Resume
    # ----------------------------

    def resume(self):

        if self.spotify_running():
            return self.spotify.resume()

        return "Spotify is not running."

    # ----------------------------
    # Next
    # ----------------------------

    def next_track(self):

        if self.spotify_running():
            return self.spotify.next_track()

        return "Spotify is not running."

    # ----------------------------
    # Previous
    # ----------------------------

    def previous_track(self):

        if self.spotify_running():
            return self.spotify.previous_track()

        return "Spotify is not running."

    # ----------------------------
    # Volume
    # ----------------------------

    def volume(self, value):

        if self.spotify_running():
            return self.spotify.set_volume(value)

        return "Spotify is not running."