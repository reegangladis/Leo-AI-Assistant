from ai.memory_manager import MemoryManager
from ai.conversation_manager import ConversationManager
from ai.token_manager import TokenManager
from agent.prompt_manager import PromptManager

class ContextManager:
    """Assembles user context, memory facts, and recent conversation history for prompt payloads."""
    
    def __init__(self):
        self.memory = MemoryManager()
        self.conversation = ConversationManager()

    def get_system_context(self) -> str:
        """Constructs the system instructions including dynamic user memory facts."""
        # Retrieve system prompt template
        base_prompt = PromptManager.PROMPTS.get("system", "You are ReeganGPT, a helpful AI Voice Assistant.")
        
        # Load user facts
        facts = self.memory.all_memory()
        facts_str = ""
        if facts:
            facts_str = "\n".join(f"- {key.replace('_', ' ').title()}: {value}" for key, value in facts.items())
            
        system_context = (
            f"{base_prompt}\n\n"
            f"### USER INFO & MEMORIES ###\n"
            f"{facts_str if facts_str else 'No user facts stored yet.'}"
        )
        return system_context

    def format_conversation_context(self, current_input: str, max_tokens: int = 3000) -> str:
        """Compiles recent messages, fitting them inside the token limit."""
        history = self.conversation.get_recent_messages()
        
        history_blocks = []
        for msg in history:
            role_label = "User" if msg["role"] == "user" else "Assistant"
            history_blocks.append(f"{role_label}: {msg['content']}")
            
        # Truncate messages to fit limit
        trimmed_history = TokenManager.fit_to_limit(history_blocks, max_tokens=max_tokens)
        
        history_str = "\n".join(trimmed_history)
        return f"{history_str}\nUser: {current_input}\nAssistant:"
