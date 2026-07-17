import urllib.parse
import webbrowser
import requests
from bs4 import BeautifulSoup
import wikipedia
from ai.provider_manager import ProviderManager

class WebSearchModule:
    """Scrapes the web, queries Wikipedia, searches Google News, and generates AI summaries."""

    @staticmethod
    def open_google_search(query: str) -> str:
        """Launches the user's web browser with a Google search for the query."""
        url = "https://www.google.com/search?q=" + urllib.parse.quote(query)
        webbrowser.open(url)
        return f"Opened Google search for '{query}' in browser."

    @staticmethod
    def get_wikipedia_summary(query: str) -> str:
        """Fetches the Wikipedia entry summary for a topic."""
        try:
            wikipedia.set_lang("en")
            # Limit to 3 sentences for speech compatibility
            summary = wikipedia.summary(query, sentences=3)
            return f"According to Wikipedia: {summary}"
        except wikipedia.exceptions.DisambiguationError as e:
            options = ", ".join(e.options[:4])
            return f"Wikipedia search is ambiguous. Did you mean: {options}?"
        except wikipedia.exceptions.PageError:
            return f"I couldn't find a Wikipedia page matching '{query}'."
        except Exception as e:
            return f"Error retrieving Wikipedia summary: {e}"

    @staticmethod
    def search_news(query: str = "latest news") -> str:
        """Queries Google News RSS to return the top 5 articles."""
        try:
            url = f"https://news.google.com/rss/search?q={urllib.parse.quote(query)}&hl=en-US&gl=US&ceid=US:en"
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.content, "xml")
            items = soup.find_all("item")[:5]
            
            if not items:
                return f"No news results found for '{query}'."
                
            headlines = f"📰 Top Headlines for '{query}':\n\n"
            for idx, item in enumerate(items, 1):
                headlines += f"{idx}. {item.title.text}\n"
            return headlines
        except Exception as e:
            return f"Failed to retrieve news: {e}"

    @staticmethod
    def ai_search(query: str) -> str:
        """Searches Google, scrapes snippet descriptions, and feeds them into the active LLM."""
        try:
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/91.0.4472.124 Safari/537.36"
                )
            }
            url = "https://www.google.com/search?q=" + urllib.parse.quote(query)
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                raise RuntimeError(f"Google returned status {response.status_code}")
                
            soup = BeautifulSoup(response.text, "html.parser")
            snippets = []
            
            # Extract top 3 search results blocks
            for block in soup.find_all("div", class_="g")[:3]:
                anchor = block.find("a")
                header = block.find("h3")
                desc_div = block.find("div", class_="VwiC3b") or block.find("span", class_="aCOpRe")
                
                if anchor and header and desc_div:
                    link = anchor["href"]
                    title = header.text
                    snippet = desc_div.text
                    snippets.append(
                        f"Source: {title} ({link})\n"
                        f"Excerpt: {snippet}"
                    )
            
            context = "\n\n".join(snippets)
            
            provider = ProviderManager.get_provider()
            if not context:
                # Fallback to standard knowledge prompt
                return provider.ask(f"Search query: '{query}'. Synthesize a summary based on your training data.")
                
            prompt = (
                f"You are Reegan AI Web Search. Synthesize a response for the query: '{query}' "
                f"based on the following real-time web search excerpts. Keep it brief and speak-friendly.\n\n"
                f"{context}"
            )
            return provider.ask(prompt)
            
        except Exception as e:
            # Fallback to offline direct generation
            provider = ProviderManager.get_provider()
            return provider.ask(
                f"Explain '{query}' using your offline knowledge bases (web search encountered error: {e})."
            )
