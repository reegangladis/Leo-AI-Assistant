import re

class ResponseFormatter:
    """Sanitizes model responses for rich text viewing and screen-to-voice speaking."""

    @classmethod
    def clean_text_for_gui(cls, text: str) -> str:
        """Formats response text for display in the customtkinter chat window."""
        if not text:
            return ""
        return text.strip()

    @classmethod
    def clean_text_for_tts(cls, text: str) -> str:
        """Processes and formats raw text into pronunciation-friendly text for pyttsx3."""
        if not text:
            return ""
        
        # 1. Omit raw blocks of code or programming snippets
        cleaned = re.sub(r"```[\s\S]*?```", "[Code block omitted for speech]", text)
        cleaned = re.sub(r"`[^`]*?`", "", cleaned)
        
        # 2. Strip standard Markdown markup tags
        cleaned = re.sub(r"\*\*|__", "", cleaned)
        cleaned = re.sub(r"\*|_", "", cleaned)
        cleaned = re.sub(r"#+\s+", "", cleaned)
        
        # 3. Replace Markdown links with just the link anchor text
        cleaned = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", cleaned)
        
        # 4. Remove Emojis and other Unicode symbol characters that read poorly
        cleaned = re.sub(r"[\U00010000-\U0010ffff]", "", cleaned)
        cleaned = cleaned.replace("🤖", "").replace("📋", "").replace("✅", "").replace("❌", "")
        cleaned = cleaned.replace("🗑", "").replace("🔔", "").replace("🎵", "").replace("📧", "")
        
        # 5. Collapse excessive whitespace
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        
        return cleaned
