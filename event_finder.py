"""
Event Finder - Main orchestrator that glues all components together.

This is the high-level API that users interact with.
"""

from typing import List, Dict, Optional
from nlp_parser import NLPParser
from search_client import SearchClient
from event_scraper import EventScraper


class EventFinder:
    """
    Main event discovery orchestrator.
    
    Combines NLP parsing, web search, and scraping to find events
    from natural language queries.
    """
    
    def __init__(
        self,
        search_api_key: Optional[str] = None,
        search_engine: str = "google",
        max_search_results: int = 10,
        scraper_timeout: int = 15
    ):
        """
        Initialize the event finder with all components.
        
        Args:
            search_api_key: SerpAPI key (or use SERP_API_KEY env var)
            search_engine: Search engine to use (google, bing, duckduckgo)
            max_search_results: Max URLs to search
            scraper_timeout: Timeout for scraping each page
        """
        self.parser = NLPParser()
        self.search_client = SearchClient(api_key=search_api_key, engine=search_engine)
        self.scraper = EventScraper(timeout=scraper_timeout)
        self.max_search_results = max_search_results
    
    def find_events(
        self,
        query: str,
        max_events: int = 10,
        filter_past: bool = True
    ) -> List[Dict]:
        """
        Find events from a natural language query.
        
        Args:
            query: Natural language query like "Find AI meetups in Boston this weekend"
            max_events: Maximum number of events to return
            filter_past: Whether to filter out past events
        
        Returns:
            List of event dictionaries with structured data
        
        Example:
            >>> finder = EventFinder()
            >>> events = finder.find_events("Find AI meetups in Boston this weekend")
            >>> for event in events:
            ...     print(event['title'], event['start_date'])
        """
        # Step 1: Parse the query
        print(f"Parsing query: {query}")
        parsed = self.parser.parse_query(query)
        print(f"  → Topic: {parsed['topic']}")
        print(f"  → Location: {parsed['location']}")
        print(f"  → Dates: {parsed['date_phrases']}")
        
        # Step 2: Build search query and search the web
        search_query = self.parser.build_search_query(parsed)
        print(f"\nSearching web: {search_query}")
        search_results = self.search_client.search(
            search_query,
            num_results=self.max_search_results
        )
        print(f"  → Found {len(search_results)} candidate URLs")
        
        # Step 3: Scrape and extract events from each URL
        all_events = []
        for i, result in enumerate(search_results, 1):
            url = result["url"]
            print(f"\n[{i}/{len(search_results)}] Scraping: {url[:80]}...")
            
            events = self.scraper.extract_events(url)
            
            if events:
                print(f"  ✓ Found {len(events)} event(s)")
                # Add search metadata to events
                for event in events:
                    event["source_url"] = url
                    event["search_snippet"] = result.get("snippet", "")
                all_events.extend(events)
            else:
                print(f"  ✗ No events found")
            
            # Stop early if we have enough
            if len(all_events) >= max_events:
                break
        
        # Step 4: Filter and clean
        print(f"\nProcessing {len(all_events)} total events...")
        cleaned_events = self._filter_and_clean(
            all_events,
            parsed,
            filter_past=filter_past
        )
        
        # Step 5: Deduplicate
        unique_events = self._deduplicate(cleaned_events)
        
        print(f"  → {len(unique_events)} unique, relevant events")
        
        return unique_events[:max_events]
    
    def _filter_and_clean(
        self,
        events: List[Dict],
        parsed_query: Dict,
        filter_past: bool = True
    ) -> List[Dict]:
        """
        Filter out invalid/irrelevant events and clean data.
        """
        from datetime import datetime
        
        filtered = []
        
        for event in events:
            # Must have a title
            if not event.get("title"):
                continue
            
            # Filter past events if requested
            if filter_past and event.get("start_date"):
                try:
                    start_dt = datetime.fromisoformat(event["start_date"].replace("Z", "+00:00"))
                    if start_dt < datetime.now(start_dt.tzinfo):
                        continue
                except (ValueError, AttributeError):
                    pass  # Keep events with unparseable dates
            
            # Clean up title (remove excess whitespace)
            event["title"] = " ".join(event["title"].split())
            
            # Ensure register_url exists
            if not event.get("register_url") and event.get("source_url"):
                event["register_url"] = event["source_url"]
            
            filtered.append(event)
        
        return filtered
    
    def _deduplicate(self, events: List[Dict]) -> List[Dict]:
        """
        Remove duplicate events based on title similarity and URL.
        
        Simple approach: exact title match or same register_url.
        Could be enhanced with fuzzy matching.
        """
        seen = set()
        unique = []
        
        for event in events:
            # Create fingerprint
            title_key = event.get("title", "").lower().strip()
            url_key = event.get("register_url", "")
            
            fingerprint = (title_key, url_key)
            
            if fingerprint not in seen and title_key:
                seen.add(fingerprint)
                unique.append(event)
        
        return unique
    
    def search_events(
        self,
        topic: str,
        location: Optional[str] = None,
        date_phrase: Optional[str] = None,
        max_events: int = 10
    ) -> List[Dict]:
        """
        Alternative API with structured parameters instead of natural language.
        
        Args:
            topic: Event topic (e.g., "AI meetups", "Python conferences")
            location: City or region
            date_phrase: Time phrase (e.g., "this weekend", "December")
            max_events: Max events to return
        
        Returns:
            List of events
        """
        # Build a query string and use the main find_events method
        query_parts = [topic]
        if location:
            query_parts.append(f"in {location}")
        if date_phrase:
            query_parts.append(date_phrase)
        
        query = " ".join(query_parts)
        return self.find_events(query, max_events=max_events)


# Example usage
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    # Check for API key
    if not os.environ.get("SERP_API_KEY"):
        print("Error: SERP_API_KEY not found in environment")
        print("Please set it in .env file or export it:")
        print("  export SERP_API_KEY='your_key_here'")
        print("\nGet a free key at https://serpapi.com/")
        exit(1)
    
    # Create finder
    finder = EventFinder()
    
    # Example queries
    queries = [
        "Find AI meetups in Boston this weekend",
        "Python conferences in San Francisco",
        "Hackathons in NYC next month",
    ]
    
    for query in queries:
        print("\n" + "=" * 80)
        print(f"QUERY: {query}")
        print("=" * 80)
        
        try:
            events = finder.find_events(query, max_events=5)
            
            print(f"\n{'='*80}")
            print(f"RESULTS: {len(events)} events found")
            print(f"{'='*80}\n")
            
            for i, event in enumerate(events, 1):
                print(f"{i}. {event['title']}")
                if event.get('start_date'):
                    print(f"   📅 {event['start_date']}")
                if event.get('location'):
                    print(f"   📍 {event['location']}")
                if event.get('register_url'):
                    print(f"   🔗 {event['register_url']}")
                print()
        
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()

