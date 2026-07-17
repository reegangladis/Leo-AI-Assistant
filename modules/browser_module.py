import webbrowser
import urllib.parse
import pywhatkit


class BrowserModule:

    @staticmethod
    def open_google():
        webbrowser.open("https://www.google.com")

    @staticmethod
    def open_youtube():
        webbrowser.open("https://www.youtube.com")

    @staticmethod
    def open_github():
        webbrowser.open("https://github.com")

    @staticmethod
    def open_chatgpt():
        webbrowser.open("https://chat.openai.com")

    @staticmethod
    def open_gmail():
        webbrowser.open("https://mail.google.com")

    @staticmethod
    def open_stackoverflow():
        webbrowser.open("https://stackoverflow.com")

    @staticmethod
    def google_search(query):
        url = (
            "https://www.google.com/search?q="
            + urllib.parse.quote(query)
        )
        webbrowser.open(url)

    @staticmethod
    def play_youtube(video):
        pywhatkit.playonyt(video)