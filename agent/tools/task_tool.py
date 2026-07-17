from agent.tool import Tool
from core.handlers.task_handler import TaskHandler

class TaskTool(Tool):
    """Agent tool wrapper for TaskHandler controls."""

    def __init__(self):
        self.handler = TaskHandler()

    def handle(self, action, parameters):
        return self.handler.handle(
            parameters["command"]
        )