from modules.browser_module import BrowserModule


class BrowserHandler:

    @staticmethod
    def handle(command):

        cmd = command.lower().strip()

        if "play" in cmd and "youtube" in cmd:
            query = cmd
            phrases_to_remove = [
                "go to youtube and play",
                "open youtube and play",
                "youtube play",
                "play",
                "on youtube",
                "to youtube"
            ]
            for phrase in sorted(phrases_to_remove, key=len, reverse=True):
                if phrase in query:
                    query = query.replace(phrase, "", 1)
            query = query.strip()
            if not query:
                query = "music"
            BrowserModule.play_youtube(query)
            return f"Playing {query} on YouTube."

        elif "open google" in cmd:
            BrowserModule.open_google()
            return "Opening Google."

        elif "open youtube" in cmd:
            BrowserModule.open_youtube()
            return "Opening YouTube."

        elif "open github" in cmd:
            BrowserModule.open_github()
            return "Opening GitHub."

        elif "open gmail" in cmd:
            BrowserModule.open_gmail()
            return "Opening Gmail."

        elif cmd.startswith("search "):
            query = command.replace("search", "", 1).strip()
            BrowserModule.google_search(query)
            return f"Searching Google for {query}."

        elif cmd.startswith("play "):
            video = command.replace("play", "", 1).strip()
            BrowserModule.play_youtube(video)
            return f"Playing {video} on YouTube."

        return "Browser command not recognized."