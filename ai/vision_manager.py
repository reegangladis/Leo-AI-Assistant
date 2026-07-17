import os
import pyautogui
from PIL import Image
import google.generativeai as genai
from ai.config_manager import AIConfigManager

class VisionManager:
    """Manages screenshot capture, image ingestion, OCR, and multimodal vision analysis."""
    
    def __init__(self):
        self.config = AIConfigManager()

    def capture_screenshot(self, filename: str = "temp_screenshot.png") -> str:
        """Captures a screen grab of the current active display and saves it to disk."""
        try:
            os.makedirs("scratch", exist_ok=True)
            path = os.path.join("scratch", filename)
            screenshot = pyautogui.screenshot()
            screenshot.save(path)
            return path
        except Exception as e:
            raise RuntimeError(f"Screenshot capture failed: {e}")

    def analyze_image(self, image_path: str, prompt: str = "Describe this image.") -> str:
        """Submits an image to the dynamically selected provider's vision model."""
        provider_name = self.config.get("provider").lower()
        model_name = self.config.get("model")
        
        # 1. Gemini Vision
        if provider_name == "gemini":
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                return "Vision Error: GEMINI_API_KEY environment variable is not set."
            try:
                genai.configure(api_key=api_key)
                
                # Match visual-capable Gemini model names
                active_model = model_name if ("flash" in model_name or "pro" in model_name) else "gemini-2.0-flash-lite"
                model = genai.GenerativeModel(active_model)
                
                img = Image.open(image_path)
                response = model.generate_content([prompt, img])
                return response.text
            except Exception as e:
                return f"Gemini Vision API Error: {e}"
                
        # 2. OpenAI Vision
        elif provider_name == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                return "Vision Error: OPENAI_API_KEY is not set."
            import base64
            import requests
            try:
                with open(image_path, "rb") as image_file:
                    base64_image = base64.b64encode(image_file.read()).decode('utf-8')
                
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}"
                }
                
                payload = {
                    "model": "gpt-4o-mini",
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpeg;base64,{base64_image}"
                                    }
                                }
                            ]
                        }
                    ]
                }
                
                response = requests.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=30
                )
                if response.status_code == 200:
                    return response.json()["choices"][0]["message"]["content"]
                return f"OpenAI Vision API Error {response.status_code}: {response.text}"
            except Exception as e:
                return f"OpenAI Vision Error: {e}"
                
        # 3. Unsupported Provider Fallback
        else:
            return (
                f"Vision capabilities are not supported on the active provider '{provider_name}'. "
                f"Please switch settings to OpenAI or Gemini to parse visual data."
            )

    def analyze_screenshot(self, prompt: str = "Describe what is currently on my screen.") -> str:
        """Saves a temporary screenshot, processes it via the active vision LLM, and cleans up."""
        try:
            path = self.capture_screenshot()
            result = self.analyze_image(path, prompt)
            
            # Clean up the temp image
            if os.path.exists(path):
                os.remove(path)
                
            return result
        except Exception as e:
            return f"Failed to perform screenshot analysis: {e}"
