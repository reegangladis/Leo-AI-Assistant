import re

from modules.alarm_module import AlarmModule


class AlarmHandler:

    @staticmethod
    def handle(command):

        command = command.lower()

        # Convert dots to colons
        command = command.replace(".", ":")

        # Remove extra spaces before am/pm
        command = command.replace(" am", "am")
        command = command.replace(" pm", "pm")

        match = re.search(
            r'(\d{1,2}:\d{2}\s?(?:am|pm))',
            command,
            re.IGNORECASE
        )

        if not match:
            return "Please tell me a valid alarm time."

        alarm_time = match.group(1).upper()

        AlarmModule.set_alarm(alarm_time)

        return f"Alarm set for {alarm_time}."