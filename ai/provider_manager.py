import os
import requests
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
import google.generativeai as genai
import ollama
from ai.config_manager import AIConfigManager

class AIProvider:
    """Base class defining standard LLM provider interface."""
    def ask(self, prompt: str, system_instruction: str = None) -> str:
        raise NotImplementedError

class GeminiProvider(AIProvider):
    """Integrates Gemini generative models using Google's SDK."""
    def __init__(self, model: str, temp: float):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set.")
        genai.configure(api_key=api_key)
        self.model_name = model
        self.temp = temp

    def ask(self, prompt: str, system_instruction: str = None) -> str:
        try:
            config = genai.types.GenerationConfig(temperature=self.temp)
            model = genai.GenerativeModel(self.model_name, system_instruction=system_instruction)
            response = model.generate_content(prompt, generation_config=config)
            return response.text
        except Exception as e:
            return f"Gemini Error: {e}"

class OllamaProvider(AIProvider):
    """Integrates local Ollama models."""
    def __init__(self, model: str, temp: float):
        self.model = model
        self.temp = temp

    def ask(self, prompt: str, system_instruction: str = None) -> str:
        try:
            messages = []
            if system_instruction:
                messages.append({"role": "system", "content": system_instruction})
            messages.append({"role": "user", "content": prompt})
            
            response = ollama.chat(
                model=self.model,
                messages=messages,
                options={"temperature": self.temp}
            )
            return response["message"]["content"]
        except Exception as e:
            return f"Ollama Error: {e}"

class OpenAIProvider(AIProvider):
    """Integrates OpenAI chat completion models using direct HTTP requests."""
    def __init__(self, model: str, temp: float):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = model
        self.temp = temp

    def ask(self, prompt: str, system_instruction: str = None) -> str:
        if not self.api_key:
            return "OpenAI Error: OPENAI_API_KEY is not set."
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            messages = []
            if system_instruction:
                messages.append({"role": "system", "content": system_instruction})
            messages.append({"role": "user", "content": prompt})
            
            data = {
                "model": self.model,
                "messages": messages,
                "temperature": self.temp
            }
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]
            return f"OpenAI Error {response.status_code}: {response.text}"
        except Exception as e:
            return f"OpenAI Error: {e}"

class AnthropicProvider(AIProvider):
    """Integrates Anthropic Claude models via direct API calls."""
    def __init__(self, model: str, temp: float):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        self.model = model
        self.temp = temp

    def ask(self, prompt: str, system_instruction: str = None) -> str:
        if not self.api_key:
            return "Anthropic Error: ANTHROPIC_API_KEY is not set."
        try:
            headers = {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json"
            }
            data = {
                "model": self.model,
                "max_tokens": 1024,
                "temperature": self.temp,
                "messages": [{"role": "user", "content": prompt}]
            }
            if system_instruction:
                data["system"] = system_instruction
                
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=data,
                timeout=30
            )
            if response.status_code == 200:
                return response.json()["content"][0]["text"]
            return f"Anthropic Error {response.status_code}: {response.text}"
        except Exception as e:
            return f"Anthropic Error: {e}"

class HuggingFaceProvider(AIProvider):
    """Integrates HuggingFace Serverless Inference API models."""
    def __init__(self, model: str, temp: float):
        self.api_key = os.getenv("HF_API_KEY")
        self.model = model
        self.temp = temp

    def ask(self, prompt: str, system_instruction: str = None) -> str:
        url = f"https://api-inference.huggingface.co/models/{self.model}"
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        try:
            full_prompt = prompt
            if system_instruction:
                full_prompt = f"{system_instruction}\n\nUser: {prompt}\nAssistant:"
            payload = {
                "inputs": full_prompt,
                "parameters": {"temperature": max(0.1, self.temp)}
            }
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=30
            )
            if response.status_code == 200:
                res_data = response.json()
                if isinstance(res_data, list) and len(res_data) > 0 and "generated_text" in res_data[0]:
                    txt = res_data[0]["generated_text"]
                    if txt.startswith(full_prompt):
                        txt = txt[len(full_prompt):].strip()
                    return txt
                return str(res_data)
            return f"HuggingFace Error {response.status_code}: {response.text}"
        except Exception as e:
            return f"HuggingFace Error: {e}"

class ProviderManager:
    """Instantiates the configured LLM provider wrapper dynamically."""
    
    @classmethod
    def get_provider(cls) -> AIProvider:
        config = AIConfigManager()
        provider_name = config.get("provider").lower()
        model = config.get("model")
        temp = config.get("temperature")
        
        if provider_name == "gemini":
            return GeminiProvider(model, temp)
        elif provider_name == "ollama":
            return OllamaProvider(model, temp)
        elif provider_name == "openai":
            return OpenAIProvider(model, temp)
        elif provider_name == "anthropic":
            return AnthropicProvider(model, temp)
        elif provider_name == "huggingface":
            return HuggingFaceProvider(model, temp)
        else:
            # Fallback to default Gemini setup
            return GeminiProvider("gemini-2.0-flash-lite", 0.7)
