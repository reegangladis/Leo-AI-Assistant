import unittest
import os
import sys

# Ensure project root is in python path
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from database.db_manager import DatabaseManager

class TestDatabaseManager(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Use a separate test database file
        DatabaseManager.DB_PATH = os.path.join("database", "test_assistant.db")
        # Remove any leftover test database
        if os.path.exists(DatabaseManager.DB_PATH):
            try:
                os.remove(DatabaseManager.DB_PATH)
            except Exception:
                pass
        cls.db = DatabaseManager()

    @classmethod
    def tearDownClass(cls):
        cls.db.conn.close()
        if os.path.exists(DatabaseManager.DB_PATH):
            try:
                os.remove(DatabaseManager.DB_PATH)
            except Exception:
                pass

        
    def test_memory_crud(self):
        # Save a fact
        self.db.set_memory("user_name", "identity", "Reegan")
        
        # Recall fact
        value = self.db.get_memory("user_name")
        self.assertEqual(value, "Reegan")
        
        # Update fact
        self.db.set_memory("user_name", "identity", "Reegan")
        value = self.db.get_memory("user_name")
        self.assertEqual(value, "Reegan")
        
    def test_tasks_crud(self):
        # Add task
        task_id = self.db.add_task("Test Reegan Voice Assistant", "high", "2026-07-20", "testing")
        self.assertIsNotNone(task_id)
        
        # List tasks
        tasks = self.db.list_tasks()
        self.assertTrue(len(tasks) > 0)
        
        # Update task status
        success = self.db.update_task_status(task_id, "completed")
        self.assertTrue(success)
        
        # Delete task
        deleted = self.db.delete_task(task_id)
        self.assertTrue(deleted)

    def test_reminders_crud(self):
        # Add reminder
        reminder_id = self.db.add_reminder("Drink water", "09:00 PM")
        self.assertIsNotNone(reminder_id)
        
        # Get pending
        reminders = self.db.get_pending_reminders()
        self.assertTrue(len(reminders) > 0)
        
        # Complete reminder
        success = self.db.update_reminder_status(reminder_id, "fired")
        self.assertTrue(success)
        
    def test_history(self):
        # Add entry
        self.db.add_history("user", "Hello assistant")
        self.db.add_history("assistant", "Hello! How can I help you?")
        
        # Fetch entries
        history = self.db.get_history(limit=5)
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["sender"], "user")
        self.assertEqual(history[1]["sender"], "assistant")

if __name__ == "__main__":
    unittest.main()
