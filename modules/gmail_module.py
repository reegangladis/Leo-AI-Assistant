import os.path
import base64
import mimetypes
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from ai.provider_manager import ProviderManager

import threading

class GmailModule:
    """Provides complete Gmail API integration for composing, sending, and searching emails."""
    
    SCOPES = [
        "https://www.googleapis.com/auth/gmail.modify"
    ]

    def __init__(self):
        self.service = None
        threading.Thread(target=self._async_auth, daemon=True).start()

    def _async_auth(self):
        try:
            self.service = self.authenticate()
        except Exception as e:
            print(f"Async Gmail Authentication failed: {e}")

    def authenticate(self):
        """Authenticates with the Google Gmail API using OAuth client credentials."""
        creds = None
        token_path = "credentials/token.json"
        credentials_path = "credentials/credentials.json"

        if os.path.exists(token_path):
            try:
                import json
                from utils.security import TokenSecurity
                decrypted = TokenSecurity.read_secure_token_file(token_path)
                info = json.loads(decrypted)
                creds = Credentials.from_authorized_user_info(info, self.SCOPES)
            except Exception as e:
                print(f"Failed to load secure Gmail token: {e}")
                creds = None

        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
                # Re-encrypt updated refreshed token
                import json
                from utils.security import TokenSecurity
                with open(token_path, "w") as token:
                    token.write(creds.to_json())
                TokenSecurity.secure_token_file(token_path)
            except Exception:
                creds = None

        if not creds or not creds.valid:
            if not os.path.exists(credentials_path):
                print("Warning: Google API credentials.json not found. Gmail running in mock mode.")
                return None
            print("Gmail token is missing or invalid. Gmail running in mock/unauthenticated mode.")
            return None

        return build(
            "gmail",
            "v1",
            credentials=creds
        )

    def get_unread_emails(self, max_results=5) -> list:
        """Retrieves summary details for top unread emails."""
        if not self.service:
            return [{"sender": "System Mock", "subject": "Please configure Gmail credentials"}]
            
        try:
            results = self.service.users().messages().list(
                userId="me",
                labelIds=["UNREAD"],
                maxResults=max_results
            ).execute()

            messages = results.get("messages", [])
            if not messages:
                return []

            email_list = []
            for message in messages:
                msg = self.service.users().messages().get(
                    userId="me",
                    id=message["id"]
                ).execute()

                headers = msg["payload"]["headers"]
                sender = "Unknown"
                subject = "No Subject"

                for header in headers:
                    if header["name"] == "From":
                        sender = header["value"]
                    elif header["name"] == "Subject":
                        subject = header["value"]

                email_list.append({
                    "id": message["id"],
                    "sender": sender,
                    "subject": subject
                })

            return email_list
        except Exception as e:
            print(f"Gmail read error: {e}")
            return []

    def get_latest_email(self) -> dict:
        """Retrieves and reads details of the single most recent email message."""
        if not self.service:
            return {"sender": "System", "subject": "Unconfigured", "body": "Gmail token missing"}
            
        try:
            results = self.service.users().messages().list(
                userId="me",
                maxResults=1
            ).execute()
            messages = results.get("messages", [])
            if not messages:
                return {}
                
            msg = self.service.users().messages().get(
                userId="me",
                id=messages[0]["id"]
            ).execute()
            
            headers = msg["payload"]["headers"]
            sender = "Unknown"
            subject = "No Subject"
            for h in headers:
                if h["name"] == "From":
                    sender = h["value"]
                elif h["name"] == "Subject":
                    subject = h["value"]
            
            # Simple text body parser
            snippet = msg.get("snippet", "")
            return {"sender": sender, "subject": subject, "body": snippet}
        except Exception as e:
            return {"error": str(e)}

    def search_emails(self, query: str) -> list:
        """Searches messages matching a standard Gmail search query syntax."""
        if not self.service:
            return []
        try:
            results = self.service.users().messages().list(
                userId="me",
                q=query,
                maxResults=5
            ).execute()
            messages = results.get("messages", [])
            
            matches = []
            for message in messages:
                msg = self.service.users().messages().get(
                    userId="me",
                    id=message["id"]
                ).execute()
                headers = msg["payload"]["headers"]
                sender, subject = "Unknown", "No Subject"
                for h in headers:
                    if h["name"] == "From":
                        sender = h["value"]
                    elif h["name"] == "Subject":
                        subject = h["value"]
                matches.append({"sender": sender, "subject": subject, "snippet": msg.get("snippet", "")})
            return matches
        except Exception as e:
            print(f"Search failed: {e}")
            return []

    def compose_ai_email(self, instructions: str) -> str:
        """Uses the dynamically active AI model to write copy for an email."""
        provider = ProviderManager.get_provider()
        prompt = (
            f"Write a professional, clear, and context-appropriate email body based on "
            f"the following details and requirements:\n\n{instructions}\n\n"
            f"Provide only the formatted email copy ready to send."
        )
        return provider.ask(prompt)

    def send_email(self, to: str, subject: str, body: str, attachment_path: str = None) -> str:
        """Sends an email with an optional local file attachment."""
        if not self.service:
            return "Email sending cancelled. Gmail authentication unavailable."
            
        try:
            if attachment_path and os.path.exists(attachment_path):
                # Use MIMEMultipart for attachments
                message = MIMEMultipart()
                message["to"] = to
                message["subject"] = subject
                message.attach(MIMEText(body))
                
                # Identify file mime type
                content_type, encoding = mimetypes.guess_type(attachment_path)
                if content_type is None or encoding is not None:
                    content_type = "application/octet-stream"
                main_type, sub_type = content_type.split("/", 1)
                
                with open(attachment_path, "rb") as f:
                    part = MIMEBase(main_type, sub_type)
                    part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header(
                        "Content-Disposition",
                        f"attachment; filename={os.path.basename(attachment_path)}"
                    )
                    message.attach(part)
            else:
                # Text-only email
                message = MIMEText(body)
                message["to"] = to
                message["subject"] = subject

            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            message_body = {"raw": raw}
            
            self.service.users().messages().send(
                userId="me",
                body=message_body
            ).execute()
            
            return "Email sent successfully."
        except Exception as e:
            return f"Failed to send email: {e}"

    def create_draft(self, to: str, subject: str, body: str) -> str:
        """Creates a draft message in the user's Gmail drafts folder."""
        if not self.service:
            return "Draft creation failed. Gmail not authenticated."
        try:
            message = MIMEText(body)
            message["to"] = to
            message["subject"] = subject
            
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            draft_body = {
                "message": {
                    "raw": raw
                }
            }
            
            self.service.users().drafts().create(
                userId="me",
                body=draft_body
            ).execute()
            
            return "Draft created successfully in your Gmail account."
        except Exception as e:
            return f"Failed to create draft: {e}"