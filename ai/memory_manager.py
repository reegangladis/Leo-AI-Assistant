from database.db_manager import DatabaseManager

class MemoryManager:
    """Manages short-term and long-term user memories via SQLite."""
    
    def __init__(self):
        self.db = DatabaseManager()

    def remember(self, key: str, value: str, category: str = "general"):
        """Saves a user memory fact to the database."""
        self.db.set_memory(key, category, value)

    def recall(self, key: str) -> str:
        """Retrieves a user memory fact from the database."""
        return self.db.get_memory(key)

    def all_memory(self) -> dict:
        """Returns all remembered facts as a dictionary."""
        rows = self.db.get_all_memory()
        return {row["key"]: row["value"] for row in rows}