import os
import requests
from dotenv import load_dotenv

load_dotenv()


class WeatherModule:

    API_KEY = os.getenv("OPENWEATHER_API_KEY")

    @staticmethod
    def get_weather(city):

        url = (
            "https://api.openweathermap.org/data/2.5/weather"
        )

        params = {
            "q": city,
            "appid": WeatherModule.API_KEY,
            "units": "metric"
        }

        response = requests.get(url, params=params)

        if response.status_code != 200:
            return "Sorry, I couldn't fetch the weather."

        data = response.json()

        temperature = data["main"]["temp"]
        description = data["weather"][0]["description"]

        return (
            f"The weather in {city.title()} is "
            f"{description} with a temperature of "
            f"{temperature}°C."
        )