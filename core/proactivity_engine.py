import threading
import time
from datetime import datetime
from ai.provider_manager import ProviderManager
from modules.calendar_module import CalendarModule
from modules.gmail_module import GmailModule
from modules.weather_module import WeatherModule
from modules.task_module import TaskModule

class ProactivityEngine:
    """Manages proactive briefings, health suggestions, and achievements for Leo."""

    def __init__(self, tts):
        self.tts = tts
        self.last_interaction_time = time.time()
        self.break_interval = 2700  # 45 minutes in seconds
        self.break_suggested = False

    def reset_activity_timer(self):
        """Called whenever the user interacts with Leo to track active time."""
        self.last_interaction_time = time.time()
        self.break_suggested = False

    def generate_daily_brief(self, city: str = "New York") -> str:
        """Assembles data from all services and uses LLM to generate a natural morning brief."""
        # 1. Fetch Weather
        try:
            weather_text = WeatherModule.get_weather(city)
        except Exception:
            weather_text = "Weather data currently unavailable."

        # 2. Fetch Calendar Events
        try:
            cal = CalendarModule()
            cal_text = cal.list_today_events()
        except Exception:
            cal_text = "Google Calendar unavailable."

        # 3. Fetch Gmail Unread Summary
        try:
            gmail = GmailModule()
            emails = gmail.get_unread_emails(max_results=3)
            if emails:
                email_text = f"You have {len(emails)} unread email(s):\n"
                for em in emails:
                    email_text += f"- From {em.get('sender')}: {em.get('subject')}\n"
            else:
                email_text = "You have no unread emails."
        except Exception:
            email_text = "Gmail sync unavailable."

        # 4. Fetch Pending Tasks
        try:
            tasks = TaskModule.list_detailed()
            pending = [t for t in tasks if t.get("status") == "pending"]
            if pending:
                task_text = f"You have {len(pending)} pending task(s):\n"
                for t in pending:
                    priority_str = f" ({t.get('priority')})" if t.get("priority") else ""
                    task_text += f"- {t.get('task')}{priority_str}\n"
            else:
                task_text = "No pending tasks in your list."
        except Exception:
            task_text = "Task list unavailable."

        # Aggregate raw brief info
        brief_data = (
            f"Weather: {weather_text}\n\n"
            f"Calendar: {cal_text}\n\n"
            f"Gmail: {email_text}\n\n"
            f"Tasks: {task_text}"
        )

        prompt = (
            "You are Leo, a highly sophisticated, friendly, and professional AI companion (similar to Jarvis).\n"
            "Generate a natural, encouraging morning briefing for the user, whom you MUST address as 'Boss'.\n"
            "Summarize the weather, calendar events, unread emails, and tasks naturally in a professional, "
            "concise, and supportive manner. Offer to suggest a task or play some music to start the day.\n\n"
            f"### Raw Brief Data ###\n{brief_data}\n\n"
            "Return ONLY Leo's briefing text. Do not include headers, quotes, or markdown wrappers."
        )

        try:
            provider = ProviderManager.get_provider()
            brief = provider.ask(prompt)
            # Clean up response if it wrapped in markdown
            if brief.startswith("```"):
                brief = "\n".join(brief.split("\n")[1:-1])
            return brief
        except Exception as e:
            # Pre-formatted fallback if provider fails
            return (
                f"Good day, Boss. I have compiled your morning brief. "
                f"Currently, {weather_text} "
                f"Regarding your schedule: {cal_text}. "
                f"{email_text} "
                f"And for your checklist: {task_text} "
                f"Let me know if you would like me to assist you with anything."
            )

    def check_break_suggestion(self) -> str:
        """Checks if the user has been working continuously and suggests a break if needed."""
        now = time.time()
        elapsed = now - self.last_interaction_time
        if elapsed > self.break_interval and not self.break_suggested:
            self.break_suggested = True
            return (
                "Boss, I noticed you have been active at your desk for over 45 minutes. "
                "I highly recommend taking a quick 5-minute break to rest your eyes and stretch. "
                "Would you like me to queue some instrumental music to help you relax?"
            )
        return ""

    def celebrate_task_completion(self, task_text: str):
        """Generates and speaks a quick natural celebration for a completed task."""
        prompt = (
            "You are Leo, the user's AI companion. Address the user as 'Boss'.\n"
            f"Celebrate that the user has completed this task: '{task_text}'.\n"
            "Keep it to one or two short, highly natural, supportive, and motivating sentences. "
            "Return only Leo's spoken response."
        )
        try:
            provider = ProviderManager.get_provider()
            celebration = provider.ask(prompt)
            self.tts.speak(celebration)
        except Exception:
            # Fallback celebration
            self.tts.speak(f"Splendid job completing '{task_text}', Boss! Let's keep this momentum going.")
