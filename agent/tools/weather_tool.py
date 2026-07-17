from agent.tool import Tool
from core.handlers.weather_handler import WeatherHandler


class WeatherTool(Tool):

    def handle(self, action, parameters):

        return WeatherHandler.handle(
            parameters["command"]
        )