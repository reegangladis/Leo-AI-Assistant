from modules.music_module import MusicModule


class MusicHandler:

    @staticmethod
    def handle(command):

        command = command.lower().strip()

        if command == "play music":
            return MusicModule.play_random()

        if command.startswith("play "):
            song = command.replace("play", "").strip()
            return MusicModule.play(song)

        if "pause" in command:
            return MusicModule.pause()

        if "resume" in command:
            return MusicModule.resume()

        if "stop music" in command:
            return MusicModule.stop()

        if "next" in command:
            return MusicModule.next_song()

        if "previous" in command:
            return MusicModule.previous_song()

        if "volume up" in command:
            return MusicModule.volume_up()

        if "volume down" in command:
            return MusicModule.volume_down()

        if "mute" in command and "unmute" not in command:
            return MusicModule.mute()

        if "unmute" in command:
            return MusicModule.unmute()

        return "I couldn't understand the music command."