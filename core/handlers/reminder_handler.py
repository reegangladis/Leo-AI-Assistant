import re
from datetime import datetime

from modules.reminder_module import ReminderModule


class ReminderHandler:

    @staticmethod
    def handle(command):

        command = command.lower().strip()

        # Convert "11.30" -> "11:30"
        command = re.sub(r'(\d{1,2})\.(\d{2})', r'\1:\2', command)

        # Convert "p.m." -> "pm"
        command = command.replace("a.m.", "am")
        command = command.replace("p.m.", "pm")
        command = command.replace("a.m", "am")
        command = command.replace("p.m", "pm")

        match = re.search(
            r"remind me to (.+?) at\s*(\d{1,2}:\d{2})\s*(am|pm)",
            command,
            re.IGNORECASE
        )

        if not match:
            return (
                "Say something like:\n"
                "'Remind me to drink water at 9:30 PM'."
            )

        task = match.group(1).strip()

        hour_min = match.group(2)

        period = match.group(3).upper()

        reminder_time = f"{hour_min} {period}"

        reminder_time = datetime.strptime(
            reminder_time,
            "%I:%M %p"
        ).strftime("%I:%M %p")

        # Save reminder
        ReminderModule.add(
            task,
            reminder_time
        )

        return (
            f"Reminder saved!\n"
            f"I'll remind you to {task} at {reminder_time}."
        )