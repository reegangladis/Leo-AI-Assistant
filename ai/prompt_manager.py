from agent.prompts.planner_prompt import PLANNER_PROMPT
from agent.prompts.reasoning_prompt import REASONING_PROMPT
from agent.prompts.memory_prompt import MEMORY_PROMPT
from agent.prompts.email_prompt import EMAIL_PROMPT
from agent.prompts.rag_prompt import RAG_PROMPT
from agent.prompts.coding_prompt import CODING_PROMPT
from agent.prompts.calendar_prompt import CALENDAR_PROMPT
from agent.prompts.web_search_prompt import WEB_SEARCH_PROMPT
from agent.prompts.vision_prompt import VISION_PROMPT
from agent.prompts.summarizer_prompt import SUMMARIZER_PROMPT
from agent.prompts.classifier_prompt import CLASSIFIER_PROMPT
from agent.prompts.system_prompt import SYSTEM_PROMPT
from agent.prompts.conversation_prompt import CONVERSATION_PROMPT
from agent.prompts.function_call_prompt import FUNCTION_CALL_PROMPT

class PromptManager:
    """Manages AI prompts library, templates, versioning, and model overrides at runtime."""
    
    # Standard prompt templates
    PROMPTS = {
        "planner": PLANNER_PROMPT,
        "reasoning": REASONING_PROMPT,
        "memory": MEMORY_PROMPT,
        "email": EMAIL_PROMPT,
        "rag": RAG_PROMPT,
        "coding": CODING_PROMPT,
        "calendar": CALENDAR_PROMPT,
        "web_search": WEB_SEARCH_PROMPT,
        "vision": VISION_PROMPT,
        "summarizer": SUMMARIZER_PROMPT,
        "classifier": CLASSIFIER_PROMPT,
        "system": SYSTEM_PROMPT,
        "conversation": CONVERSATION_PROMPT,
        "function_call": FUNCTION_CALL_PROMPT
    }

    # Prompt versions/variants storage
    _versions = {}
    
    # Model-specific prompt overrides
    _model_prompts = {}

    @classmethod
    def get(cls, name: str, model: str = None, version: str = None, **kwargs) -> str:
        """Retrieves and formats a prompt template, applying version or model overrides if defined."""
        resolved_prompt = None
        
        # Check model-specific override
        if model:
            model_key = f"{name}_{model.lower()}"
            resolved_prompt = cls._model_prompts.get(model_key)
            
        # Check version-specific override
        if not resolved_prompt and version:
            version_key = f"{name}_{version.lower()}"
            resolved_prompt = cls._versions.get(version_key)
            
        # Fallback to standard prompt
        if not resolved_prompt:
            resolved_prompt = cls.PROMPTS.get(name)
            
        if not resolved_prompt:
            raise ValueError(f"Prompt template '{name}' not found in library.")
            
        try:
            return resolved_prompt.format(**kwargs)
        except KeyError as e:
            # Returns unformatted string to prevent crash if arguments are incomplete
            print(f"Warning: Prompt formatting missing key parameter: {e}")
            return resolved_prompt

    @classmethod
    def register_version(cls, name: str, version: str, prompt_text: str):
        """Registers a specific version variant of a prompt."""
        key = f"{name}_{version.lower()}"
        cls._versions[key] = prompt_text

    @classmethod
    def register_model_override(cls, name: str, model_name: str, prompt_text: str):
        """Registers a model-specific override for a prompt template."""
        key = f"{name}_{model_name.lower()}"
        cls._model_prompts[key] = prompt_text

    @classmethod
    def update_prompt(cls, name: str, prompt_text: str):
        """Dynamically switches a prompt template at runtime."""
        cls.PROMPTS[name] = prompt_text
