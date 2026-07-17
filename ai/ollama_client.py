import ollama


class OllamaClient:

    def __init__(self, model="gemma:2b"):
        self.model = model

    def ask(self, prompt):

        try:

            response = ollama.chat(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            return response["message"]["content"]

        except Exception as e:

            return f"Ollama Error: {e}"