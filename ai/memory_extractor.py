import json

from ai.ollama_client import OllamaClient


class MemoryExtractor:

    def __init__(self):

        self.ai = OllamaClient()

    def extract(self, text):

        prompt = f"""
You are a memory extraction AI.

Your ONLY job is deciding whether the user is telling permanent personal information.

Remember ONLY these kinds of information:

- Name
- Age
- Birthday
- City
- Country
- Occupation
- School
- College
- Favorite Color
- Favorite Food
- Favorite Movie
- Favorite Music
- Favorite Language
- Pet
- Hobbies
- Relationship Status

DO NOT remember:

- Questions
- Commands
- Requests
- Weather
- Time
- News
- General knowledge
- Conversations
- AI questions

If nothing should be remembered return ONLY:

{{"remember": false}}

If something should be remembered return ONLY valid JSON:

{{
"remember": true,
"key": "...",
"value": "..."
}}

User:

{text}
"""

        response = self.ai.ask(prompt)

        try:

            return json.loads(response)

        except Exception:

            return {"remember": False}