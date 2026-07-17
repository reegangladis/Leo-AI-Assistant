import os.path
import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

import threading

class CalendarModule:
    """Manages Google Calendar synchronization, meeting scheduling, and alerts."""
    
    SCOPES = ["https://www.googleapis.com/auth/calendar"]

    def __init__(self):
        self.service = None
        threading.Thread(target=self._async_auth, daemon=True).start()

    def _async_auth(self):
        try:
            self.service = self.authenticate()
        except Exception as e:
            print(f"Async Calendar Authentication failed: {e}")

    def authenticate(self):
        """Authenticates with Google APIs using OAuth2 credentials."""
        creds = None
        token_path = "credentials/calendar_token.json"
        credentials_path = "credentials/credentials.json"
        
        # Load token if it exists
        if os.path.exists(token_path):
            try:
                import json
                from utils.security import TokenSecurity
                decrypted = TokenSecurity.read_secure_token_file(token_path)
                info = json.loads(decrypted)
                creds = Credentials.from_authorized_user_info(info, self.SCOPES)
            except Exception as e:
                print(f"Failed to load secure Calendar token: {e}")
                creds = None
            
        # Refresh token if expired
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
                # Re-encrypt updated refreshed token
                from utils.security import TokenSecurity
                with open(token_path, "w") as token:
                    token.write(creds.to_json())
                TokenSecurity.secure_token_file(token_path)
            except Exception:
                creds = None
                
        # Run local login flow if needed
        if not creds or not creds.valid:
            if not os.path.exists(credentials_path):
                print("Warning: Google API credentials.json not found. Calendar operating in mock mode.")
                return None
                
            print("Google Calendar token is missing or invalid. Calendar running in mock/unauthenticated mode.")
            return None
                
        return build("calendar", "v3", credentials=creds)

    def list_today_events(self) -> str:
        """Retrieves and lists events starting from current moment."""
        if not self.service:
            return "Google Calendar is not authenticated (credentials.json missing from credentials/ directory)."
            
        try:
            now = datetime.datetime.utcnow().isoformat() + "Z"
            events_result = self.service.events().list(
                calendarId="primary",
                timeMin=now,
                maxResults=10,
                singleEvents=True,
                orderBy="startTime"
            ).execute()
            events = events_result.get("items", [])
            
            if not events:
                return "No upcoming events found."
                
            response = "📅 Upcoming Calendar Events:\n"
            for event in events:
                start = event["start"].get("dateTime", event["start"].get("date"))
                response += f"- {event['summary']} starting at {start} (Event ID: {event['id']})\n"
            return response
        except Exception as e:
            return f"Failed to retrieve events: {e}"

    def create_event(self, summary: str, start_time_iso: str, description: str = None) -> str:
        """Creates a calendar event (assumes 1 hour duration). start_time_iso format: 'YYYY-MM-DDTHH:MM:SS'."""
        if not self.service:
            return "Google Calendar is not authenticated."
            
        try:
            start_dt = datetime.datetime.fromisoformat(start_time_iso)
            end_dt = start_dt + datetime.timedelta(hours=1)
            
            event_body = {
                "summary": summary,
                "description": description or "Created by Reegan AI Assistant",
                "start": {
                    "dateTime": start_dt.isoformat(),
                    "timeZone": "UTC"
                },
                "end": {
                    "dateTime": end_dt.isoformat(),
                    "timeZone": "UTC"
                }
            }
            
            event = self.service.events().insert(
                calendarId="primary",
                body=event_body
            ).execute()
            return f"Event created successfully: '{summary}' at {start_time_iso}."
        except Exception as e:
            return f"Failed to create event: {e}"

    def delete_event(self, event_id: str) -> str:
        """Deletes a calendar event."""
        if not self.service:
            return "Google Calendar is not authenticated."
            
        try:
            self.service.events().delete(
                calendarId="primary",
                eventId=event_id
            ).execute()
            return f"Event {event_id} deleted successfully."
        except Exception as e:
            return f"Failed to delete event: {e}"

    def reschedule_event(self, event_id: str, new_start_iso: str) -> str:
        """Reschedules an existing event to a new start time."""
        if not self.service:
            return "Google Calendar is not authenticated."
            
        try:
            event = self.service.events().get(calendarId="primary", eventId=event_id).execute()
            
            start_dt = datetime.datetime.fromisoformat(new_start_iso)
            end_dt = start_dt + datetime.timedelta(hours=1)
            
            event["start"]["dateTime"] = start_dt.isoformat()
            event["end"]["dateTime"] = end_dt.isoformat()
            
            self.service.events().update(
                calendarId="primary",
                eventId=event_id,
                body=event
            ).execute()
            return f"Event rescheduled successfully to {new_start_iso}."
        except Exception as e:
            return f"Failed to reschedule event: {e}"