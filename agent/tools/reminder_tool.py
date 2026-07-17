from agent.tool import Tool
from core.handlers.reminder_handler import ReminderHandler


class ReminderTool(Tool):

    def handle(self, action, parameters):

        return ReminderHandler.handle(
            parameters["command"]
        )