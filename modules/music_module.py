import os
import random
import subprocess
import pyautogui


class MusicModule:

    MUSIC_FOLDER = "assets/music"

    # -----------------------------
    # Play Random Song
    # -----------------------------

    @staticmethod
    def play_random():

        if not os.path.exists(MusicModule.MUSIC_FOLDER):
            return "Music folder not found."

        songs = [
            s for s in os.listdir(MusicModule.MUSIC_FOLDER)
            if s.endswith((".mp3", ".wav"))
        ]

        if not songs:
            return "No songs found."

        song = random.choice(songs)

        subprocess.Popen(
            os.path.join(
                MusicModule.MUSIC_FOLDER,
                song
            ),
            shell=True
        )

        return f"Playing {song}"

    # -----------------------------
    # Play Specific Song
    # -----------------------------

    @staticmethod
    def play(song_name):

        if not os.path.exists(MusicModule.MUSIC_FOLDER):
            return "Music folder not found."

        songs = os.listdir(MusicModule.MUSIC_FOLDER)

        for song in songs:

            if song_name.lower() in song.lower():

                subprocess.Popen(
                    os.path.join(
                        MusicModule.MUSIC_FOLDER,
                        song
                    ),
                    shell=True
                )

                return f"Playing {song}"

        return "Song not found."

    # -----------------------------
    # Media Controls
    # -----------------------------

    @staticmethod
    def pause():

        pyautogui.press("playpause")

        return "Music paused."

    @staticmethod
    def resume():

        pyautogui.press("playpause")

        return "Music resumed."

    @staticmethod
    def stop():

        pyautogui.press("stop")

        return "Music stopped."

    @staticmethod
    def next_song():

        pyautogui.press("nexttrack")

        return "Playing next song."

    @staticmethod
    def previous_song():

        pyautogui.press("prevtrack")

        return "Playing previous song."

    @staticmethod
    def volume_up():

        for _ in range(5):
            pyautogui.press("volumeup")

        return "Volume increased."

    @staticmethod
    def volume_down():

        for _ in range(5):
            pyautogui.press("volumedown")

        return "Volume decreased."

    @staticmethod
    def mute():

        pyautogui.press("volumemute")

        return "Muted."

    @staticmethod
    def unmute():

        pyautogui.press("volumemute")

        return "Unmuted."