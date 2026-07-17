import re

from modules.gmail_module import GmailModule


class GmailHandler:

    def __init__(self):
        self.gmail = GmailModule()

    def handle(self, command):

        command = command.lower()

        # Example:
        # Send email to abc@gmail.com

        match = re.search(
            r"send (?:an )?email to ([^\s]+@[^\s]+)",
            command
        )

        if match:

            recipient = match.group(1)

            return (
                "SEND_EMAIL",
                recipient
            )

        return (
            "Say something like:\n"
            "'Send email to john@gmail.com'"
        )