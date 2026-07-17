import re

from modules.spotify_module import SpotifyModule


class SpotifyHandler:

    spotify = SpotifyModule()

    @staticmethod
    def handle(command):

        command = command.lower()

        # Pause

        if "pause" in command:

            return SpotifyHandler.spotify.pause()

        # Resume

        if "resume" in command:

            return SpotifyHandler.spotify.resume()

        # Next

        if "next" in command:

            return SpotifyHandler.spotify.next()

        # Previous

        if "previous" in command:

            return SpotifyHandler.spotify.previous()

        # Volume

        match = re.search(
            r"volume (\d+)",
            command
        )

        if match:

            volume = int(match.group(1))

            return SpotifyHandler.spotify.set_volume(volume)

        # Play song

        match = re.search(
            r"play (.+)",
            command
        )

        if match:

            song = match.group(1)

            return SpotifyHandler.spotify.play_song(song)

        return "Spotify command not recognized."