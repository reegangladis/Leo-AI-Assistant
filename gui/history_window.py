import customtkinter as ctk
from ai.conversation_manager import ConversationManager

class HistoryWindow(ctk.CTkToplevel):
    """Dialogue log reader showing past queries and assistant responses from the SQLite database."""

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.conv_mgr = ConversationManager()

        self.title("Reegan AI - Dialogue History")
        self.geometry("600x600")
        self.focus_force()

        # Title Label
        ctk.CTkLabel(
            self,
            text="📜 Conversation History Logs",
            font=("Arial", 22, "bold")
        ).pack(pady=20)

        # Scrollable Dialogue Box
        self.log_box = ctk.CTkTextbox(self, font=("Arial", 14), spacing1=5, spacing2=5)
        self.log_box.pack(padx=20, pady=10, fill="both", expand=True)

        # Actions Container
        self.actions = ctk.CTkFrame(self, fg_color="transparent")
        self.actions.pack(fill="x", pady=20)

        # Clear History Button
        ctk.CTkButton(
            self.actions,
            text="Delete History Log",
            fg_color="#D21F3C",
            hover_color="#8B0000",
            width=150,
            command=self.clear_logs
        ).pack(side="left", padx=50)

        # Close Button
        ctk.CTkButton(
            self.actions,
            text="Close Window",
            fg_color="grey",
            width=100,
            command=self.destroy
        ).pack(side="right", padx=50)

        self.load_history()

    def load_history(self):
        """Fetches and prints the SQLite conversation history in the textbox."""
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        
        history = self.conv_mgr.get_raw_history(limit=100)
        if not history:
            self.log_box.insert("end", "No past conversation history found.")
            self.log_box.configure(state="disabled")
            return

        for entry in history:
            sender = entry["sender"].title()
            msg = entry["message"]
            time_stamp = entry["timestamp"][:19].replace("T", " ")
            self.log_box.insert("end", f"[{time_stamp}] {sender}: {msg}\n\n")
            
        self.log_box.configure(state="disabled")

    def clear_logs(self):
        """Wipes conversation history database entries and updates GUI."""
        self.conv_mgr.clear_history()
        self.load_history()
