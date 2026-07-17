from click import command


class IntentRouter:

    @staticmethod
    def get_intent(command: str):

        print(">>> IntentRouter Loaded <<<")

        command = command.lower().strip()

        # ----------------------------
        # Browser
        # ----------------------------

        if any(word in command for word in [
            "google",
            "youtube",
            "github",
            "gmail",
            "search",
            "open website",
            "open web",
            "open browser"
        ]):
            return "browser"

        # ----------------------------
        # System
        # ----------------------------

        if any(word in command for word in [
            "notepad",
            "calculator"
        ]):
            return "system"

        # ----------------------------
        # Time
        # ----------------------------

        if "time" in command:
            return "time"

        # ----------------------------
        # Memory
        # ----------------------------

        if any(word in command for word in [
            "my name",
            "favorite",
            "favourite",
            "what's my",
            "what is my",
            "i live",
            "where do i live"
        ]):
            return "memory"

        # ----------------------------
        # Weather
        # ----------------------------

        if "weather" in command:
            return "weather"

        # ----------------------------
        # Date
        # ----------------------------

        if any(word in command for word in [
            "date",
            "today",
            "day",
            "what day"
        ]):
            return "date"

        # ----------------------------
        # Alarm
        # ----------------------------

        if "alarm" in command or "wake me" in command:
            return "alarm"

        # ----------------------------
        # Reminder
        # ----------------------------

        if any(word in command for word in [
            "remind",
            "reminder"
        ]):
            return "reminder"

        # ----------------------------
        # Task Manager
        # ----------------------------

        print("Checking Task Intent:", command)

        if (
            "task" in command
            or "tasks" in command
            or "todo" in command
            or "to-do" in command
            or "show my task" in command
            or "show tasks" in command
            or "list tasks" in command
            or "clear tasks" in command
            or ("add" in command and "task" in command)
            or ("delete" in command and "task" in command)
            or ("remove" in command and "task" in command)
            or ("finish" in command and "task" in command)
            or ("complete" in command and "task" in command)
        ):
            return "task"

        # ----------------------------
        # Music
        # ----------------------------

        if (
            command.startswith("play ")
            or "music" in command
            or "song" in command
            or "pause" in command
            or "resume" in command
            or "next" in command
            or "previous" in command
            or "volume" in command
            or "mute" in command
            or "unmute" in command
            or "stop music" in command
            or "spotify" in command
            or "playlist" in command
            or "liked songs" in command
        ):
            return "music"
        
        # ----------------------------
        # Gmail
        # ----------------------------

        if any(word in command for word in [
            "email",
            "emails",
            "gmail",
            "inbox",
            "mail"
        ]):
            return "gmail"
        # ----------------------------
        # Gmail
        # ----------------------------

        if any(word in command for word in [

            "email",
            "gmail",
            "mail",
            "send email",
            "send mail"

        ]):

            return "gmail"

        # ----------------------------
        # AI Fallback
        # ----------------------------

        return "ai"