from agent.tool import Tool
from core.handlers.music_handler import MusicHandler


class MusicTool(Tool):

    def __init__(self):

        self.handler = MusicHandler()

    def handle(self, action, parameters):

        return self.handler.handle(
            parameters["command"]
        )