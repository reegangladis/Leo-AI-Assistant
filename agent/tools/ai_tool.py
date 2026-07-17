from agent.tool import Tool
from core.handlers.ai_handler import AIHandler


class AITool(Tool):

    def __init__(self):

        self.ai = AIHandler()

    def handle(self, action, parameters):

        return self.ai.handle(
            parameters["command"]
        )