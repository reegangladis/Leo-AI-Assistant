
from urllib import response

from click import command

from ai.memory_manager import MemoryManager
from ai.memory_extractor import MemoryExtractor

from core.intent_router import IntentRouter

from core.handlers.browser_handler import BrowserHandler
from core.handlers.system_handler import SystemHandler
from core.handlers.time_handler import TimeHandler
from core.handlers.memory_handler import MemoryHandler
from core.handlers.ai_handler import AIHandler
from core.handlers.weather_handler import WeatherHandler
from core.handlers.date_handler import DateHandler
from core.handlers.alarm_handler import AlarmHandler
from core.handlers.reminder_handler import ReminderHandler
from core.handlers.task_handler import TaskHandler
from core.handlers.music_handler import MusicHandler
from core.handlers.spotify_handler import SpotifyHandler
from core.handlers.smart_music_handler import SmartMusicHandler
from core.handlers.gmail_handler import GmailHandler

import core.intent_router

print(core.intent_router.__file__)


class CommandProcessor:

    def __init__(self):
        self.ai_handler = AIHandler()
        self.memory = MemoryManager()
        self.extractor = MemoryExtractor()
        self.memory_handler = MemoryHandler()
        self.task_handler = TaskHandler()
        self.gmail_handler = GmailHandler()

    def process(self, command):

        command = command.lower().strip()

        intent = IntentRouter.get_intent(command)

        print(f"Intent -> {intent}")

        if intent == "browser":
            return BrowserHandler.handle(command)

        elif intent == "system":
            return SystemHandler.handle(command)

        elif intent == "time":
            return TimeHandler.handle()

        elif intent == "memory":

            response = self.memory_handler.handle(command)

            if response:
                return response
            
        elif intent == "weather":
            return WeatherHandler.handle(command)
        
        elif intent == "date":
            return DateHandler.handle()
        
        elif intent == "alarm":
            return AlarmHandler.handle(command)
        elif intent == "reminder":
            return ReminderHandler.handle(command)
        # ----------------------------
        # Task Handler
        # ----------------------------

        elif intent == "task":
            return self.task_handler.handle(command)
        elif intent == "music":
            return MusicHandler.handle(command)
        elif intent == "spotify":
            return SpotifyHandler.handle(command)
        elif intent == "music":
            return SmartMusicHandler.handle(command)
        elif intent == "gmail":
            return self.gmail_handler.handle(command)
        # ----------------------------------
        # AI Memory Extraction
        # ----------------------------------

        memory = self.extractor.extract(command)

        if memory.get("remember"):

            self.memory.remember(
                memory["key"],
                memory["value"]
            )

            return (
                f"I'll remember that your "
                f"{memory['key']} is {memory['value']}."
            )

        

        

        # ----------------------------------
        # AI Fallback
        # ----------------------------------

        return self.ai_handler.handle(command)