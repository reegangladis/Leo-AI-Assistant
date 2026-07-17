from datetime import datetime


class DateModule:

    @staticmethod
    def get_date():

        today = datetime.now()

        return today.strftime("%A, %d %B %Y")