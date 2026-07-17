import threading
import time
from datetime import datetime

from modules.reminder_module import ReminderModule
from core.text_to_speech import TextToSpeech
from gui.notification_manager import NotificationManager


class ReminderChecker:

    def __init__(self):

        self.tts = TextToSpeech()

    def start(self):

        threading.Thread(
            target=self.check_loop,
            daemon=True
        ).start()

    def check_loop(self):

        while True:

            reminders = ReminderModule.load()

            current_time = datetime.now().strftime("%I:%M %p")

            updated = []

            for reminder in reminders:

                if reminder["time"] == current_time:

                    NotificationManager.notify(
                        "🔔 Reminder",
                        reminder["task"]
                    )

                    self.tts.speak(
                        f"Reminder. {reminder['task']}"
                    )

                else:

                    updated.append(reminder)

            ReminderModule.save(updated)

            # Check every 30 seconds
            time.sleep(30)