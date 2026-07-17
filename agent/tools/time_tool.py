from agent.tool import Tool
from core.handlers.time_handler import TimeHandler


class TimeTool(Tool):

    def handle(self, action, parameters):

        return TimeHandler.handle()