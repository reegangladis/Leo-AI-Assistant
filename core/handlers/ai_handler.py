from ai.provider_manager import ProviderManager

class AIHandler:
    """Handles default AI chat responses using the dynamically configured provider."""

    def handle(self, command: str) -> str:
        provider = ProviderManager.get_provider()
        return provider.ask(command)