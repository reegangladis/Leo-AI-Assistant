from database.db_manager import DatabaseManager

class ConversationManager:
    """Manages dialogue history state, persisting conversation logs to SQLite."""
    
    def __init__(self):
        self.db = DatabaseManager()

    def add_message(self, sender: str, text: str):
        """Adds a user or assistant message to the database history."""
        self.db.add_history(sender, text)

    def get_recent_messages(self, limit: int = 15) -> list:
        """Retrieves recent messages formatted as a list of role/content dictionaries."""
        history = self.db.get_history(limit=limit)
        formatted = []
        for entry in history:
            role = "user" if entry["sender"].lower() == "user" else "assistant"
            formatted.append({"role": role, "content": entry["message"]})
        return formatted

    def get_raw_history(self, limit: int = 50) -> list:
        """Retrieves raw history rows from SQLite."""
        return self.db.get_history(limit=limit)
        
    def clear_history(self):
        """Clears all conversation history from the database."""
        cursor = self.db.conn.cursor()
        cursor.execute("DELETE FROM history")
        self.db.conn.commit()
