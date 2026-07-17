class TokenManager:
    """Estimates and manages model token budgets to prevent exceeding context window limits."""
    
    @staticmethod
    def count_tokens(text: str) -> int:
        """Estimates token count of a given text block based on word count (approx. 4 characters/token)."""
        if not text:
            return 0
        # Quick estimate: characters / 4 + words * 0.1 for basic approximation
        char_count = len(text)
        word_count = len(text.split())
        return int(char_count / 4.0 + word_count * 0.1)

    @classmethod
    def fit_to_limit(cls, texts: list, max_tokens: int = 4096) -> list:
        """Truncates text list from the beginning to fit within specified token limits."""
        fitted = []
        current_tokens = 0
        
        # Traverse backwards (most recent messages first)
        for t in reversed(texts):
            tokens = cls.count_tokens(t)
            if current_tokens + tokens <= max_tokens:
                fitted.insert(0, t)
                current_tokens += tokens
            else:
                break
        return fitted
