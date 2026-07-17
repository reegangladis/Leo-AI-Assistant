from ai.memory_manager import MemoryManager


class MemoryHandler:

    def __init__(self):
        self.memory = MemoryManager()

    def handle(self, command):

        command = command.lower().strip()

        # -----------------------------
        # Name
        # -----------------------------

        if command.startswith("my name is"):

            name = command.replace(
                "my name is",
                "",
                1
            ).strip().title()

            self.memory.remember("name", name)

            return f"Nice to meet you, {name}. I'll remember your name."

        if "what's my name" in command or "what is my name" in command:

            name = self.memory.recall("name")

            if name:
                return f"Your name is {name}."

            return "I don't know your name yet."

        # -----------------------------
        # Favorite Language
        # -----------------------------

        if command.startswith("my favorite language is"):

            language = command.replace(
                "my favorite language is",
                "",
                1
            ).strip().title()

            self.memory.remember(
                "favorite_language",
                language
            )

            return f"I'll remember that your favorite language is {language}."

        if (
            "what's my favorite language" in command
            or "what is my favorite language" in command
        ):

            language = self.memory.recall(
                "favorite_language"
            )

            if language:
                return f"Your favorite language is {language}."

            return "You haven't told me your favorite language yet."

        # -----------------------------
        # Favorite Color
        # -----------------------------

        if command.startswith("my favorite color is"):

            color = command.replace(
                "my favorite color is",
                "",
                1
            ).strip().title()

            self.memory.remember(
                "favorite_color",
                color
            )

            return f"I'll remember that your favorite color is {color}."

        if (
            "what's my favorite color" in command
            or "what is my favorite color" in command
        ):

            color = self.memory.recall(
                "favorite_color"
            )

            if color:
                return f"Your favorite color is {color}."

            return "You haven't told me your favorite color yet."

        # -----------------------------
        # City
        # -----------------------------

        if command.startswith("i live in"):

            city = command.replace(
                "i live in",
                "",
                1
            ).strip().title()

            self.memory.remember("city", city)

            return f"I'll remember that you live in {city}."

        if "where do i live" in command:

            city = self.memory.recall("city")

            if city:
                return f"You live in {city}."

            return "I don't know where you live yet."

        return None