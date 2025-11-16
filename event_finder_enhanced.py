"""
Enhanced Event Finder with Hugging Face Models

Upgraded version that uses transformer models for better accuracy.
"""

from typing import List, Dict, Optional
from hf_nlp_enhanced import HFEnhancedNLPParser, QueryRewriter
from search_client import SearchClient
from hf_smart_extractor import SmartEventExtractor
from hf_semantic_ranker import SemanticEventRanker
from event_scraper import EventScraper


class EnhancedEventFinder:
    """
    Event finder powered by Hugging Face transformer models.
    
    Improvements over basic version:
    - Better intent classification
    - Robust slot extraction
    - QA-based event extraction
    - Semantic ranking and deduplication
    """
    
    def __init__(
        self,
        search_api_key: Optional[str] = None,
        use_gpu: bool = False,  # Set to True if you have GPU
        search_engine: str = "google"
    ):
        """
        Initialize enhanced event finder.
        
        Args:
            search_api_key: SerpAPI key
            use_gpu: Whether to use GPU for HF models
            search_engine: Search engine to use
        """
        print("\n" + "="*80)
        print("Initializing Enhanced Event Finder with Hugging Face Models")
        print("="*80 + "\n")
        
        # HF-powered components
        print("Loading NLP models...")
        self.nlp_parser = HFEnhancedNLPParser(use_gpu=use_gpu)
        self.query_rewriter = QueryRewriter(use_gpu=use_gpu)
        self.smart_extractor = SmartEventExtractor(use_gpu=use_gpu)
        self.semantic_ranker = SemanticEventRanker(use_gpu=use_gpu)
        
        # Classic components
        self.search_client = SearchClient(api_key=search_api_key, engine=search_engine)
        self.basic_scraper = EventScraper()
        
        print("\n✓ All components initialized!\n")
    
    def find_events(
        self,
        query: str,
        max_events: int = 10,
        max_urls_to_scrape: int = 10,
        use_smart_extraction: bool = True,
        use_semantic_ranking: bool = True
    ) -> List[Dict]:
        """
        Find events using enhanced NLP pipeline.
        
        Args:
            query: Natural language query
            max_events: Maximum events to return
            max_urls_to_scrape: Maximum URLs to scrape
            use_smart_extraction: Use QA model for extraction
            use_semantic_ranking: Use semantic similarity for ranking
        
        Returns:
            List of ranked, deduplicated events
        """
        print(f"\n{'='*80}")
        print(f"ENHANCED EVENT FINDER")
        print(f"Query: {query}")
        print(f"{'='*80}\n")
        
        # Step 1: Parse with HF models
        print("Step 1: Parsing query with HF models...")
        parsed = self.nlp_parser.parse_query_enhanced(query)
        print(f"  Intent: {parsed['intent']} (confidence: {parsed['intent_confidence']:.2f})")
        print(f"  Topic: {parsed['topic']}")
        print(f"  Location: {parsed['location']}")
        print(f"  Date range: {parsed['date_range']}")
        print(f"  Preferences: {parsed['preferences']}")
        
        # Step 2: Rewrite query for search
        print("\nStep 2: Optimizing search query...")
        search_query = self.query_rewriter.rewrite_for_search(parsed)
        print(f"  Original: {query}")
        print(f"  Optimized: {search_query}")
        
        # Step 3: Search web
        print(f"\nStep 3: Searching web (max {max_urls_to_scrape} URLs)...")
        search_results = self.search_client.search(search_query, max_urls_to_scrape)
        print(f"  → Found {len(search_results)} candidate URLs")
        
        # Step 4: Extract events
        print(f"\nStep 4: Extracting events...")
        all_events = []
        
        for i, result in enumerate(search_results, 1):
            url = result["url"]
            print(f"\n  [{i}/{len(search_results)}] {url[:70]}...")
            
            # Fetch HTML
            html = self.basic_scraper.fetch_html(url)
            if not html:
                print("    ✗ Failed to fetch")
                continue
            
            # Extract events
            if use_smart_extraction:
                events = self.smart_extractor.extract_from_html(html, url)
            else:
                events = self.basic_scraper.extract_events(url, html)
            
            # Add metadata
            for event in events:
                event["source_url"] = url
                event["search_snippet"] = result.get("snippet", "")
            
            all_events.extend(events)
            print(f"    ✓ Extracted {len(events)} event(s)")
        
        print(f"\n  Total extracted: {len(all_events)} events")
        
        # Step 5: Filter invalid events
        print("\nStep 5: Filtering events...")
        valid_events = [e for e in all_events if e.get("title")]
        print(f"  → {len(valid_events)} valid events")
        
        if not valid_events:
            print("\n✗ No valid events found")
            return []
        
        # Step 6: Deduplicate
        print("\nStep 6: Deduplicating...")
        if use_semantic_ranking:
            unique_events = self.semantic_ranker.deduplicate_events(valid_events)
        else:
            # Simple title-based dedup
            seen = set()
            unique_events = []
            for event in valid_events:
                key = event.get("title", "").lower()
                if key and key not in seen:
                    seen.add(key)
                    unique_events.append(event)
        
        print(f"  → {len(unique_events)} unique events")
        
        # Step 7: Rank by relevance
        print("\nStep 7: Ranking by relevance...")
        if use_semantic_ranking:
            ranked_events = self.semantic_ranker.rank_events(
                query,
                unique_events,
                top_k=max_events
            )
        else:
            ranked_events = unique_events[:max_events]
        
        print(f"\n{'='*80}")
        print(f"✓ COMPLETE: Returning {len(ranked_events)} events")
        print(f"{'='*80}\n")
        
        return ranked_events
    
    def find_events_structured(
        self,
        topic: str,
        location: Optional[str] = None,
        date_range: Optional[Dict] = None,
        preferences: Optional[Dict] = None,
        max_events: int = 10
    ) -> List[Dict]:
        """
        Find events using structured parameters.
        
        Args:
            topic: Event topic
            location: City or region
            date_range: {"start": iso_date, "end": iso_date}
            preferences: {"online": bool, "free": bool, etc.}
            max_events: Max results
        
        Returns:
            List of events
        """
        # Build query string
        query_parts = [topic]
        
        if location:
            query_parts.append(f"in {location}")
        
        if date_range:
            query_parts.append("events")
        
        if preferences:
            if preferences.get("online"):
                query_parts.append("online")
            if preferences.get("free"):
                query_parts.append("free")
        
        query = " ".join(query_parts)
        
        return self.find_events(query, max_events=max_events)


# Example usage
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    if not os.environ.get("SERP_API_KEY"):
        print("Error: SERP_API_KEY not found")
        print("This demo requires a SerpAPI key")
        print("Get one at https://serpapi.com/")
        exit(1)
    
    # Create enhanced finder
    finder = EnhancedEventFinder(use_gpu=False)  # Set to True if you have GPU
    
    # Test queries
    queries = [
        "Find AI meetups in Boston this weekend",
        "Looking for cheap online cybersec events next month"
    ]
    
    for query in queries:
        events = finder.find_events(
            query,
            max_events=5,
            max_urls_to_scrape=5
        )
        
        print("\n" + "="*80)
        print(f"RESULTS FOR: {query}")
        print("="*80 + "\n")
        
        for i, event in enumerate(events, 1):
            print(f"{i}. {event['title']}")
            if event.get("start_date"):
                print(f"   📅 {event['start_date']}")
            if event.get("location"):
                print(f"   📍 {event['location']}")
            if event.get("relevance_score"):
                print(f"   ⭐ Relevance: {event['relevance_score']:.3f}")
            print(f"   🔗 {event['register_url']}")
            print()

