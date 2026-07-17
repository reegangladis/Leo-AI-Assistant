from datetime import datetime


class TimeHandler:

    @staticmethod
    def handle():

        current_time = datetime.now().strftime("%I:%M %p")

        return f"The time is {current_time}."