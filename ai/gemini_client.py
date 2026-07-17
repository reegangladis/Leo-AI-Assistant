import os

import google.generativeai as genai

from dotenv import load_dotenv


class GeminiClient:

    def __init__(self):

        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("Gemini API Key not found.")

        genai.configure(api_key=api_key)

        self.model = genai.GenerativeModel("gemini-2.0-flash-lite")

    def ask(self, prompt):

        try:

            response = self.model.generate_content(prompt)

            return response.text

        except Exception as e:

            return f"Gemini Error: {e}"