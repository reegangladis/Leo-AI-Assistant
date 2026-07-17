from agent.tool import Tool
from core.handlers.browser_handler import BrowserHandler

class BrowserTool(Tool):
    """Agent tool wrapper for BrowserHandler controls."""

    def handle(self, action, parameters):
        return BrowserHandler.handle(
            parameters["command"]
        )