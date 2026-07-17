import webbrowser
import urllib.parse
import pywhatkit

class YouTubeModule:
    """Handles YouTube queries and video playback triggers."""

    @staticmethod
    def play(video_name: str) -> str:
        """Finds and plays the requested video on YouTube."""
        try:
            pywhatkit.playonyt(video_name)
            return f"Searching and playing '{video_name}' on YouTube."
        except Exception as e:
            # Fallback to a standard browser query URL
            url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(video_name)
            webbrowser.open(url)
            return f"Opened YouTube search results for '{video_name}' (play trigger failed: {e})."

    @staticmethod
    def search(query: str) -> str:
        """Opens the browser to YouTube search results for the query."""
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
        webbrowser.open(url)
        return f"Opened YouTube search for '{query}'."
