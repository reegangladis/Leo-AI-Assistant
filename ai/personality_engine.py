import json
from database.db_manager import DatabaseManager

class PersonalityEngine:
    """Manages emotional classification, context sensitivity, and habit learning for Leo."""
    
    def __init__(self):
        self.db = DatabaseManager()
        
    def analyze_emotion(self, text: str) -> str:
        """Quickly classifies user emotional context to customize responses."""
        text_lower = text.lower()
        if any(w in text_lower for w in ["tired", "exhausted", "sleepy", "fatigued"]):
            return "tired"
        if any(w in text_lower for w in ["sad", "depressed", "lonely", "down"]):
            return "sad"
        if any(w in text_lower for w in ["stressed", "anxious", "busy", "hectic"]):
            return "stressed"
        if any(w in text_lower for w in ["happy", "great", "awesome", "excited", "good"]):
            return "happy"
        return "neutral"
        
    def get_supportive_response(self, emotion: str) -> str:
        """Returns a supportive companion opening based on emotional state."""
        if emotion == "tired":
            return "I detect you've had a long day, Boss. Would you like me to suggest a short break, queue some relaxing music, or postpone today's remaining tasks?"
        elif emotion == "sad":
            return "I'm right here with you, Boss. If there is anything I can do to make your workload lighter, please let me know."
        elif emotion == "stressed":
            return "Take a deep breath, Boss. We can handle this list together. Let me know if I should organize your pending tasks to prioritize what is urgent."
        elif emotion == "happy":
            return "Fantastic to see you in high spirits, Boss! Let's make today highly productive. What shall we tackle first?"
        return ""

    def track_action(self, action_type: str, item_name: str):
        """Tracks user activity to learn patterns (frequently opened apps, websites, songs)."""
        try:
            key = f"habit_{action_type}"
            raw_data = self.db.get_config(key) or "{}"
            counts = json.loads(raw_data)
            counts[item_name] = counts.get(item_name, 0) + 1
            self.db.set_config(key, json.dumps(counts))
        except Exception as e:
            print(f"Error tracking habit action: {e}")

    def get_top_habits(self, action_type: str, limit: int = 3) -> list:
        """Returns the top most frequent items for a given habit type."""
        try:
            key = f"habit_{action_type}"
            raw_data = self.db.get_config(key) or "{}"
            counts = json.loads(raw_data)
            sorted_items = sorted(counts.items(), key=lambda x: x[1], reverse=True)
            return [item[0] for item in sorted_items[:limit]]
        except Exception:
            return []

    def generate_automation_suggestions(self) -> str:
        """Proactively suggests automations based on learned user habits."""
        top_apps = self.get_top_habits("app")
        top_sites = self.get_top_habits("website")
        top_songs = self.get_top_habits("song")
        
        suggestions = []
        if top_apps:
            suggestions.append(f"open {top_apps[0]} to start your session")
        if top_sites:
            suggestions.append(f"navigate to your favorite site: {top_sites[0]}")
        if top_songs:
            suggestions.append(f"play your favorite song: '{top_songs[0]}'")
            
        if suggestions:
            return "Based on your recent habits, Boss, I could automatically " + " and ".join(suggestions) + " on startup. Would you like me to configure this?"
        return "I am currently monitoring your work habits, Boss. I will suggest helpful startup shortcuts once I identify your patterns."
