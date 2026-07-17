from modules.weather_module import WeatherModule


class WeatherHandler:

    @staticmethod
    def handle(command):

        command = command.lower()

        city = "bangalore"

        if " in " in command:
            city = command.split(" in ")[1].strip()

        return WeatherModule.get_weather(city)