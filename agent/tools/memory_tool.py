from agent.tool import Tool
from core.handlers.memory_handler import MemoryHandler


class MemoryTool(Tool):

    def __init__(self):

        self.handler = MemoryHandler()

    def handle(self, action, parameters):

        return self.handler.handle(
            parameters["command"]
        )