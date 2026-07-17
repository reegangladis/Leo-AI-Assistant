from agent.tool import Tool
from core.handlers.date_handler import DateHandler


class DateTool(Tool):

    def handle(self, action, parameters):

        return DateHandler.handle()