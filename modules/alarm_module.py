import threading
import time
from datetime import datetime

from core.text_to_speech import TextToSpeech


class AlarmModule:

    @staticmethod
    def set_alarm(alarm_time):

        def alarm():

            print(f"Alarm set for {alarm_time}")

            while True:

                current = datetime.now().strftime("%I:%M %p")

                if current == alarm_time:

                    tts = TextToSpeech()

                    for _ in range(5):
                        tts.speak("Wake up! Your alarm is ringing.")

                    break

                time.sleep(10)

        threading.Thread(
            target=alarm,
            daemon=True
        ).start()