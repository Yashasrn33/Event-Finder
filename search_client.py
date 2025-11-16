"""
Search Client - Integrates with web search APIs to find event pages.

Supports SerpAPI (which wraps Google, Bing, DuckDuckGo, etc.)
"""

import os
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class SearchClient:
    """Web search client using SerpAPI."""
    
    def __init__(self, api_key: Optional[str] = None, engine: str = "google"):
        """
        Initialize search client.
        
        Args:
            api_key: SerpAPI key (or set SERP_API_KEY env var)
            engine: Search engine to use (google, bing, duckduckgo)
        """
        self.api_key = api_key or os.environ.get("SERP_API_KEY")
        if not self.api_key:
            raise ValueError(
                "SerpAPI key required. Set SERP_API_KEY env var or pass api_key parameter. "
                "Get a free key at https://serpapi.com/"
            )
        
        self.engine = engine
        self.base_url = "https://serpapi.com/search"
    
    def search(self, query: str, num_results: int = 10) -> List[Dict]:
        """
        Search the web for query and return candidate URLs.
        
        Args:
            query: Search query string
            num_results: Maximum number of results to return
        
        Returns:
            List of dicts with title, url, snippet
        """
        params = {
            "engine": self.engine,
            "q": query,
            "api_key": self.api_key,
            "num": num_results
        }
        
        try:
            response = requests.get(
                self.base_url,
                params=params,
                timeout=15
            )
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            print(f"Search API error: {e}")
            return []
        
        # Parse results
        results = []
        organic_results = data.get("organic_results", [])
        
        for item in organic_results:
            result = {
                "title": item.get("title", ""),
                "url": item.get("link", ""),
                "snippet": item.get("snippet", ""),
                "position": item.get("position", 0)
            }
            
            # Filter out results without URLs
            if result["url"]:
                results.append(result)
        
        return results[:num_results]
    
    def search_events(
        self,
        topic: str,
        location: Optional[str] = None,
        date_phrase: Optional[str] = None,
        num_results: int = 10
    ) -> List[Dict]:
        """
        Convenience method to search for events with structured parameters.
        
        Args:
            topic: Event topic (e.g., "AI meetups")
            location: City or region
            date_phrase: Time phrase (e.g., "this weekend")
            num_results: Max results to return
        
        Returns:
            List of search results
        """
        query_parts = [topic]
        
        if location:
            query_parts.append(location)
        
        if date_phrase:
            query_parts.append(date_phrase)
        
        # Add "events" if not already present
        query_lower = " ".join(query_parts).lower()
        if "event" not in query_lower and "meetup" not in query_lower:
            query_parts.append("events")
        
        query = " ".join(query_parts)
        return self.search(query, num_results)


# Example usage and testing
if __name__ == "__main__":
    # For testing without API key
    api_key = os.environ.get("SERP_API_KEY")
    
    if not api_key:
        print("No SERP_API_KEY found in environment.")
        print("Get a free key at https://serpapi.com/")
        print("\nExample output structure:")
        example = [
            {
                "title": "AI Meetup - Boston Tech Week",
                "url": "https://example.com/event",
                "snippet": "Join us for an AI meetup this weekend...",
                "position": 1
            }
        ]
        print(example)
    else:
        client = SearchClient(api_key)
        
        print("Testing search functionality...")
        results = client.search_events(
            topic="AI meetups",
            location="Boston",
            date_phrase="this weekend",
            num_results=5
        )
        
        print(f"\nFound {len(results)} results:")
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result['title']}")
            print(f"   URL: {result['url']}")
            print(f"   Snippet: {result['snippet'][:100]}...")

