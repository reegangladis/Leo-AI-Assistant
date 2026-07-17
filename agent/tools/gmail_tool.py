from agent.tool import Tool
from core.handlers.gmail_handler import GmailHandler


class GmailTool(Tool):

    def __init__(self):

        self.handler = GmailHandler()

    def handle(self, action, parameters):

        return self.handler.handle(
            parameters["command"]
        )