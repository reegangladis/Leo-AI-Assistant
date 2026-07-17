from database.db_manager import DatabaseManager

class ReminderModule:
    """Manages reminders utilizing the SQLite database manager."""

    @staticmethod
    def load():
        """Loads all pending reminders from SQLite."""
        db = DatabaseManager()
        rows = db.get_pending_reminders()
        return [
            {
                "id": row["id"],
                "task": row["reminder_text"],
                "time": row["reminder_time"]
            }
            for row in rows
        ]

    @staticmethod
    def save(reminders):
        """Saves reminders back, marking missing ones as completed."""
        db = DatabaseManager()
        pending = db.get_pending_reminders()
        
        # Build set of active IDs
        active_ids = {r["id"] for r in reminders if "id" in r}
        
        for item in pending:
            if item["id"] not in active_ids:
                # Mark as fired/completed
                db.update_reminder_status(item["id"], "completed")

    @staticmethod
    def add(task, reminder_time, type='one-time'):
        """Adds a new reminder to the database."""
        db = DatabaseManager()
        db.add_reminder(task, reminder_time, type)