import unittest
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from dotenv import load_dotenv
load_dotenv()

from ai.config_manager import AIConfigManager
from ai.prompt_manager import PromptManager
from ai.provider_manager import ProviderManager

class TestAIAgentSubsystem(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.config = AIConfigManager()
        
    def test_config_management(self):
        # Set and get config variables
        self.config.set("temperature", 0.5)
        self.assertEqual(self.config.get("temperature"), 0.5)
        
        self.config.set("streaming", True)
        self.assertTrue(self.config.get("streaming"))
        
        self.config.set("provider", "gemini")
        self.assertEqual(self.config.get("provider"), "gemini")

    def test_prompt_manager(self):
        # Register a version override
        PromptManager.register_version("planner", "v2", "Version 2 prompt: {command}")
        
        # Resolve prompt
        prompt = PromptManager.get("planner", version="v2", command="test command")
        self.assertEqual(prompt, "Version 2 prompt: test command")
        
        # Test model-specific override
        PromptManager.register_model_override("planner", "llama", "Llama override: {command}")
        prompt = PromptManager.get("planner", model="llama", command="test command")
        self.assertEqual(prompt, "Llama override: test command")

    def test_provider_resolution(self):
        # Check standard resolution
        provider = ProviderManager.get_provider()
        self.assertIsNotNone(provider)

if __name__ == "__main__":
    unittest.main()

