import threading
import time
import os
from datetime import datetime, timedelta
from gui.notification_manager import NotificationManager
from modules.system_module import SystemModule
from modules.calendar_module import CalendarModule
from modules.gmail_module import GmailModule
from modules.weather_module import WeatherModule

class ProactivityDaemon:
    """Always-on background monitoring thread for battery alerts, meetings, emails, weather, and break reminders."""
    
    def __init__(self, main_window):
        self.main_window = main_window
        self.tts = main_window.tts
        self.config = main_window.config
        
        self.last_battery_alert = 0
        self.last_break_alert = time.time()
        self.last_weather_check = 0
        self.last_email_check = 0
        self.last_calendar_check = 0
        self.last_downloads_check = time.time()
        
        self.downloads_path = os.path.expanduser("~/Downloads")
        self.known_downloads = set()
        self._initialize_downloads()
        
        self.is_running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.is_running = False

    def _initialize_downloads(self):
        """Builds initial index of downloads folder to track new files."""
        try:
            if os.path.exists(self.downloads_path):
                self.known_downloads = set(os.listdir(self.downloads_path))
        except Exception:
            pass

    def _monitor_loop(self):
        while self.is_running:
            try:
                now = time.time()
                
                # Check metrics only when main window is in Idle/Timeout or Speaking states (app is active)
                # 1. Battery Monitor (Every 5 minutes)
                if now - self.last_battery_alert > 300:
                    self._check_battery()
                    self.last_battery_alert = now
                
                # 2. Work break reminder (Every 1.5 hours = 5400s)
                if now - self.last_break_alert > 5400:
                    self._check_break()
                    self.last_break_alert = now
                    
                # 3. Calendar Meetings (Every 2 minutes)
                if now - self.last_calendar_check > 120:
                    self._check_calendar()
                    self.last_calendar_check = now
                    
                # 4. Unread Gmail (Every 3 minutes)
                if now - self.last_email_check > 180:
                    self._check_emails()
                    self.last_email_check = now
                    
                # 5. Rain check (Every 30 minutes)
                if now - self.last_weather_check > 1800:
                    self._check_weather()
                    self.last_weather_check = now
                    
                # 6. New downloads (Every 10 seconds)
                if now - self.last_downloads_check > 10:
                    self._check_downloads()
                    self.last_downloads_check = now

            except Exception as e:
                print(f"[Proactivity Daemon] Error in monitor loop: {e}")
                
            time.sleep(2)

    def _check_battery(self):
        status = SystemModule.get_battery_status()
        charge = status.get("charge", 100)
        charging = status.get("charging", True)
        
        if charge <= 20 and not charging:
            msg = f"Boss, your battery is currently at {charge}%. Please connect a charger."
            NotificationManager.notify("Battery Warning", msg)
            if self.config.get("voice_notifications"):
                self.tts.speak(msg)

    def _check_break(self):
        msg = "Boss, you have been working continuously. I recommend taking a short break."
        NotificationManager.notify("Break Suggestion", msg)
        if self.config.get("voice_notifications"):
            self.tts.speak(msg)

    def _check_calendar(self):
        cal = CalendarModule()
        if not cal.service:
            return
        try:
            now_iso = datetime.utcnow().isoformat() + "Z"
            events_result = cal.service.events().list(
                calendarId="primary",
                timeMin=now_iso,
                maxResults=3,
                singleEvents=True,
                orderBy="startTime"
            ).execute()
            events = events_result.get("items", [])
            for event in events:
                start_str = event["start"].get("dateTime")
                if not start_str:
                    continue
                start_time = datetime.fromisoformat(start_str.replace("Z", "+00:00")).replace(tzinfo=None)
                diff = start_time - datetime.utcnow()
                if timedelta(minutes=9) <= diff <= timedelta(minutes=10):
                    summary = event.get("summary", "a meeting")
                    msg = f"Boss, your meeting '{summary}' starts in 10 minutes."
                    NotificationManager.notify("Upcoming Meeting", msg)
                    if self.config.get("voice_notifications"):
                        self.tts.speak(msg)
        except Exception:
            pass

    def _check_emails(self):
        gmail = GmailModule()
        if not gmail.service:
            return
        try:
            results = gmail.service.users().messages().list(
                userId="me",
                labelIds=["UNREAD"],
                maxResults=10
            ).execute()
            messages = results.get("messages", [])
            count = len(messages)
            if count > 0:
                msg = f"Boss, you have {count} unread email(s) in your Gmail inbox."
                NotificationManager.notify("Gmail Alert", msg)
        except Exception:
            pass

    def _check_weather(self):
        city = self.config.get("city") or "New York"
        try:
            weather = WeatherModule.get_weather(city)
            if "rain" in weather.lower() or "shower" in weather.lower():
                msg = "Boss, it is likely to rain today. You might want to grab an umbrella."
                NotificationManager.notify("Weather Warning", msg)
                if self.config.get("voice_notifications"):
                    self.tts.speak(msg)
        except Exception:
            pass

    def _check_downloads(self):
        try:
            if not os.path.exists(self.downloads_path):
                return
            current_files = set(os.listdir(self.downloads_path))
            new_files = current_files - self.known_downloads
            if new_files:
                for file in new_files:
                    msg = f"Boss, new download completed: {file}"
                    NotificationManager.notify("Download Complete", msg)
                self.known_downloads = current_files
        except Exception:
            pass
