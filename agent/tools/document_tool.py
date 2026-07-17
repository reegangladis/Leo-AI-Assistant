from agent.tool import Tool
from utils.document_ai import DocumentReader
from ai.provider_manager import ProviderManager
import os

class DocumentTool(Tool):
    """Agent tool wrapper for Document AI operations."""
    
    def handle(self, action, parameters):
        filepath = parameters.get("filepath", "")
        if not filepath:
            return "Error: Document filepath not provided."
            
        filepath = filepath.strip('"\'')
        if not os.path.exists(filepath):
            # Attempt to find in workspace Cwd if relative
            if not os.path.isabs(filepath):
                filepath = os.path.join(os.getcwd(), filepath)
                
        if not os.path.exists(filepath):
            return f"Error: Document file '{filepath}' not found."
            
        text = DocumentReader.read_file(filepath)
        if text.startswith("Error"):
            return text
            
        # Limit text length for prompt payloads
        text_truncated = text[:25000]
        
        try:
            provider = ProviderManager.get_provider()
        except Exception:
            return f"Provider Error: Dynamic LLM provider currently unavailable. Truncated content: {text_truncated[:300]}"
        
        if action == "read":
            return f"Document Content ({filepath}):\n\n{text_truncated}"
            
        elif action == "summarize":
            prompt = f"Summarize this document content concisely, highlighting the key takeaway points, Boss:\n\n{text_truncated}"
            return provider.ask(prompt)
            
        elif action == "explain":
            query = parameters.get("query", "Explain the key concepts of this document.")
            prompt = f"Based on this document, answer/explain the query: '{query}'. Context:\n\n{text_truncated}"
            return provider.ask(prompt)
            
        elif action == "translate":
            lang = parameters.get("language", "Spanish")
            prompt = f"Translate the following document content into {lang}, Boss:\n\n{text_truncated}"
            return provider.ask(prompt)
            
        elif action == "flashcards":
            prompt = f"Generate a set of educational flashcards (Q&A format) summarizing this document, Boss:\n\n{text_truncated}"
            return provider.ask(prompt)
            
        return f"Unknown document action: {action}"
