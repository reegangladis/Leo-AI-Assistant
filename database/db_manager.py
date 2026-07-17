import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    """Manages the SQLite database for Reegan AI Voice Assistant."""
    
    DB_PATH = os.path.join("database", "assistant.db")
    
    def __init__(self):
        # Ensure database directory exists
        os.makedirs(os.path.dirname(self.DB_PATH), exist_ok=True)
        self.conn = self._get_connection()
        self.initialize_tables()
        
    def _get_connection(self):
        """Returns a connection to the SQLite database."""
        conn = sqlite3.connect(self.DB_PATH, check_same_thread=False)
        conn.row_factory = sqlite3.Row  # Access columns by name
        return conn
        
    def initialize_tables(self):
        """Creates the necessary tables if they do not exist."""
        cursor = self.conn.cursor()
        
        # 1. Memory Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memory (
                key TEXT PRIMARY KEY,
                category TEXT,
                value TEXT,
                updated_at TEXT
            )
        """)
        
        # 2. Tasks Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL,
                priority TEXT,
                due_date TEXT,
                category TEXT,
                status TEXT DEFAULT 'pending'
            )
        """)
        
        # 3. Reminders Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reminder_text TEXT NOT NULL,
                reminder_time TEXT NOT NULL,
                type TEXT DEFAULT 'one-time',
                status TEXT DEFAULT 'pending'
            )
        """)
        
        # 4. History Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        
        # 5. Config Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        
        # 6. Logs Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT,
                component TEXT,
                message TEXT,
                timestamp TEXT
            )
        """)
        
        self.conn.commit()

    # --- Memory Query Helper ---
    def set_memory(self, key, category, value):
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO memory (key, category, value, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET
                value=excluded.value,
                category=excluded.category,
                updated_at=excluded.updated_at
        """, (key, category, value, now))
        self.conn.commit()

    def get_memory(self, key):
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM memory WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row[0] if row else None

    def get_all_memory(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT key, category, value FROM memory")
        return [dict(row) for row in cursor.fetchall()]

    # --- Tasks Query Helper ---
    def add_task(self, task, priority=None, due_date=None, category=None):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO tasks (task, priority, due_date, category)
            VALUES (?, ?, ?, ?)
        """, (task, priority, due_date, category))
        self.conn.commit()
        return cursor.lastrowid

    def list_tasks(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tasks")
        return [dict(row) for row in cursor.fetchall()]

    def delete_task(self, task_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def update_task_status(self, task_id, status):
        cursor = self.conn.cursor()
        cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
        self.conn.commit()
        return cursor.rowcount > 0

    # --- Reminders Query Helper ---
    def add_reminder(self, reminder_text, reminder_time, type='one-time'):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO reminders (reminder_text, reminder_time, type)
            VALUES (?, ?, ?)
        """, (reminder_text, reminder_time, type))
        self.conn.commit()
        return cursor.lastrowid

    def get_pending_reminders(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM reminders WHERE status = 'pending'")
        return [dict(row) for row in cursor.fetchall()]

    def update_reminder_status(self, reminder_id, status):
        cursor = self.conn.cursor()
        cursor.execute("UPDATE reminders SET status = ? WHERE id = ?", (status, reminder_id))
        self.conn.commit()
        return cursor.rowcount > 0

    # --- History Query Helper ---
    def add_history(self, sender, message):
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO history (sender, message, timestamp)
            VALUES (?, ?, ?)
        """, (sender, message, now))
        self.conn.commit()

    def get_history(self, limit=100):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM history ORDER BY id DESC LIMIT ?", (limit,))
        return [dict(row) for row in reversed(cursor.fetchall())]

    # --- Config Query Helper ---
    def set_config(self, key, value):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO config (key, value)
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value
        """, (key, str(value)))
        self.conn.commit()

    def get_config(self, key, default=None):
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM config WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row[0] if row else default

    # --- Logging Query Helper ---
    def add_log(self, level, component, message):
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO logs (level, component, message, timestamp)
            VALUES (?, ?, ?, ?)
        """, (level, component, message, now))
        self.conn.commit()
