from database.db_manager import DatabaseManager

class TaskModule:
    """Provides methods to add, remove, and list tasks using SQLite."""
    
    @staticmethod
    def load():
        """Loads tasks from database. Kept for backwards compatibility."""
        db = DatabaseManager()
        rows = db.list_tasks()
        return [row["task"] for row in rows]

    @staticmethod
    def save(tasks):
        """Saves tasks to database by resetting it. Kept for compatibility."""
        db = DatabaseManager()
        # To emulate old full list rewrite:
        cursor = db.conn.cursor()
        cursor.execute("DELETE FROM tasks")
        for t in tasks:
            cursor.execute("INSERT INTO tasks (task) VALUES (?)", (t,))
        db.conn.commit()

    @staticmethod
    def add(task, priority="medium", due_date=None, category="general"):
        """Adds a task to SQLite."""
        db = DatabaseManager()
        db.add_task(task, priority, due_date, category)

    @staticmethod
    def remove(index):
        """Removes a task by its display index (0-based)."""
        db = DatabaseManager()
        rows = db.list_tasks()
        if 0 <= index < len(rows):
            task_id = rows[index]["id"]
            task_text = rows[index]["task"]
            db.delete_task(task_id)
            return task_text
        return None

    @staticmethod
    def clear():
        """Clears all tasks."""
        db = DatabaseManager()
        cursor = db.conn.cursor()
        cursor.execute("DELETE FROM tasks")
        db.conn.commit()

    @staticmethod
    def list():
        """Lists tasks."""
        db = DatabaseManager()
        rows = db.list_tasks()
        # Return simple list of strings to match expected format
        return [row["task"] for row in rows]
        
    @staticmethod
    def list_detailed():
        """Lists detailed task dictionaries (id, task, priority, status, etc.)."""
        db = DatabaseManager()
        return db.list_tasks()
        
    @staticmethod
    def mark_completed(index):
        """Marks a task as completed by index."""
        db = DatabaseManager()
        rows = db.list_tasks()
        if 0 <= index < len(rows):
            task_id = rows[index]["id"]
            db.update_task_status(task_id, "completed")
            return rows[index]["task"]
        return None