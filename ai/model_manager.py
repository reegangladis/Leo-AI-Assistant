import ollama
from ai.config_manager import AIConfigManager

class ModelManager:
    """Manages metadata for supported models and active model selection."""
    
    SUPPORTED_MODELS = {
        "gemini": ["gemini-2.0-flash-lite", "gemini-1.5-flash", "gemini-1.5-pro"],
        "ollama": ["gemma:2b", "llama3:8b", "mistral", "phi3", "qwen2.5-coder", "deepseek-coder:1.3b"],
        "openai": ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
        "anthropic": ["claude-3-5-sonnet-latest", "claude-3-haiku-20240307"],
        "huggingface": ["mistralai/Mistral-7B-Instruct-v0.2", "meta-llama/Meta-Llama-3-8B-Instruct"]
    }

    def __init__(self):
        self.config = AIConfigManager()

    def get_supported_models(self, provider: str = None) -> list:
        """Returns lists of supported models, optionally filtered by provider."""
        if provider:
            return self.SUPPORTED_MODELS.get(provider.lower(), [])
        return self.SUPPORTED_MODELS

    def get_ollama_local_models(self) -> list:
        """Queries the local Ollama daemon to return list of already pulled models."""
        try:
            models_info = ollama.list()
            return [m["model"] for m in models_info.get("models", [])]
        except Exception:
            return []

    def update_active_model(self, provider: str, model_name: str):
        """Sets the system provider and model configuration."""
        self.config.set("provider", provider)
        self.config.set("model", model_name)
