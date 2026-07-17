import json
import re


class JSONParser:

    @staticmethod
    def extract(response):

        # Remove markdown
        response = response.replace("```json", "")
        response = response.replace("```", "")

        match = re.search(
            r"\[.*\]",
            response,
            re.DOTALL
        )

        if not match:
            raise ValueError("No JSON found.")

        return json.loads(match.group())