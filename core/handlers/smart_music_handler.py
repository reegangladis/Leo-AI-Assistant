import re

from modules.smart_music_controller import SmartMusicController


class SmartMusicHandler:

    controller = SmartMusicController()

    @staticmethod
    def handle(command):

        command = command.lower()

        # ----------------------------
        # Pause
        # ----------------------------

        if "pause" in command:
            return SmartMusicHandler.controller.pause()

        # ----------------------------
        # Resume
        # ----------------------------

        if "resume" in command:
            return SmartMusicHandler.controller.resume()

        # ----------------------------
        # Next
        # ----------------------------

        if "next" in command:
            return SmartMusicHandler.controller.next_track()

        # ----------------------------
        # Previous
        # ----------------------------

        if "previous" in command:
            return SmartMusicHandler.controller.previous_track()

        # ----------------------------
        # Volume
        # ----------------------------

        match = re.search(r"volume (\d+)", command)

        if match:

            return SmartMusicHandler.controller.volume(
                int(match.group(1))
            )

        # ----------------------------
        # Play Song
        # ----------------------------

        match = re.search(r"play (.+)", command)

        if match:

            song = match.group(1)

            return SmartMusicHandler.controller.play(song)

        return "Tell me which song to play."