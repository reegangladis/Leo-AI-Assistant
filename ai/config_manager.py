from database.db_manager import DatabaseManager

class AIConfigManager:
    """Manages AI LLM and embedding configurations, persisting them in SQLite."""
    
    DEFAULTS = {
        "provider": "gemini",  # gemini, ollama, openai, anthropic, huggingface
        "model": "gemini-2.0-flash-lite",  # Default model
        "temperature": "0.7",
        "top_p": "0.9",
        "max_tokens": "1024",
        "streaming": "False",
        "timeout": "30.0",
        "embedding_model": "all-MiniLM-L6-v2",
        "prompt_selection": "system",
        "reasoning_mode": "False",
        "voice_speed": "175",
        "voice_id": "",
        "font_scale": "1.0",
        "caption_mode": "False",
        "color_theme": "Blue",
        "high_contrast": "False"
    }

    def __init__(self):
        self.db = DatabaseManager()
        # Initialize defaults if not already present in the database
        for key, val in self.DEFAULTS.items():
            if self.db.get_config(key) is None:
                self.db.set_config(key, val)

    def get(self, key: str):
        """Retrieves a configuration value and parses it to its proper type."""
        val = self.db.get_config(key)
        if val is None:
            val = self.DEFAULTS.get(key)
            
        if val is None:
            return None

        # Parse string boolean representations
        if str(val).lower() == "true":
            return True
        if str(val).lower() == "false":
            return False
            
        # Parse numeric representations
        try:
            if "." in str(val):
                return float(val)
            return int(val)
        except ValueError:
            return str(val)

    def set(self, key: str, value):
        """Sets a configuration value in SQLite."""
        self.db.set_config(key, str(value))
        
    def get_all(self):
        """Returns all configuration keys and values."""
        return {key: self.get(key) for key in self.DEFAULTS.keys()}
