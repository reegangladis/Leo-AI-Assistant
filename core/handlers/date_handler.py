from modules.date_module import DateModule


class DateHandler:

    @staticmethod
    def handle():

        today = DateModule.get_date()

        return f"Today is {today}."