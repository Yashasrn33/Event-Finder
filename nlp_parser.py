"""
NLP Parser - Extracts structured information from natural language queries.

Uses spaCy for NER (Named Entity Recognition) and dateparser for date normalization.
"""

import spacy
import dateparser
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class NLPParser:
    """Parses user queries into structured intent + slots."""
    
    def __init__(self):
        """Initialize spaCy model for NER."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            raise RuntimeError(
                "spaCy model not found. Please run: python -m spacy download en_core_web_sm"
            )
    
    def parse_query(self, text: str) -> Dict:
        """
        Parse natural language query into structured slots.
        
        Args:
            text: User query like "Find AI meetups in Boston this weekend"
        
        Returns:
            Dict with intent, location, date_phrases, topic, and normalized dates
        """
        doc = self.nlp(text)
        
        # Extract entities
        location = self._extract_location(doc)
        date_phrases = self._extract_dates(doc)
        topic = self._extract_topic(doc)
        
        # Normalize dates to actual datetime objects
        parsed_dates = self._normalize_dates(date_phrases)
        
        return {
            "intent": "find_events",
            "location": location,
            "date_phrases": date_phrases,
            "topic": topic,
            "parsed_dates": parsed_dates,
            "date_range": self._compute_date_range(parsed_dates)
        }
    
    def _extract_location(self, doc) -> Optional[str]:
        """Extract location from named entities (GPE = Geo-Political Entity)."""
        for ent in doc.ents:
            if ent.label_ in ("GPE", "LOC", "FAC"):  # city, location, facility
                return ent.text
        return None
    
    def _extract_dates(self, doc) -> List[str]:
        """Extract date/time phrases from text."""
        dates = []
        for ent in doc.ents:
            if ent.label_ in ("DATE", "TIME"):
                dates.append(ent.text)
        return dates
    
    def _extract_topic(self, doc) -> str:
        """
        Extract topic keywords by removing stop words, locations, and dates.
        """
        topic_tokens = []
        
        for token in doc:
            # Skip if it's a stop word, punctuation, or named entity we don't want
            if token.is_stop or token.is_punct:
                continue
            if token.ent_type_ in ("GPE", "LOC", "DATE", "TIME", "FAC"):
                continue
            
            # Skip common query words
            if token.text.lower() in ("find", "search", "look", "looking", "show", "get"):
                continue
            
            topic_tokens.append(token.text)
        
        topic = " ".join(topic_tokens).strip()
        return topic if topic else "events"
    
    def _normalize_dates(self, date_phrases: List[str]) -> List[datetime]:
        """Convert date phrases to datetime objects using dateparser."""
        parsed = []
        for phrase in date_phrases:
            dt = dateparser.parse(
                phrase,
                settings={
                    'PREFER_DATES_FROM': 'future',  # Assume future events
                    'RELATIVE_BASE': datetime.now()
                }
            )
            if dt:
                parsed.append(dt)
        return parsed
    
    def _compute_date_range(self, parsed_dates: List[datetime]) -> Optional[Dict]:
        """
        Compute start and end date range from parsed dates.
        
        If one date is given, assume it's the start, and end is +7 days.
        If multiple dates, use min/max.
        """
        if not parsed_dates:
            return None
        
        if len(parsed_dates) == 1:
            start = parsed_dates[0]
            # If it's a specific date, give a range around it
            # For "this weekend", dateparser gives us Saturday, so extend to Sunday
            end = start + timedelta(days=2)
            return {"start": start, "end": end}
        
        # Multiple dates: use range
        return {
            "start": min(parsed_dates),
            "end": max(parsed_dates)
        }
    
    def build_search_query(self, parsed: Dict) -> str:
        """
        Build a web search query from parsed slots.
        
        Args:
            parsed: Output from parse_query()
        
        Returns:
            Search query string
        """
        query_parts = []
        
        # Add topic
        if parsed.get("topic"):
            query_parts.append(parsed["topic"])
        
        # Add "events" or "meetups" if not already in topic
        topic_lower = parsed.get("topic", "").lower()
        if "event" not in topic_lower and "meetup" not in topic_lower:
            query_parts.append("events")
        
        # Add location
        if parsed.get("location"):
            query_parts.append(parsed["location"])
        
        # Add date context
        if parsed.get("date_phrases"):
            # Use the original phrase for more natural search
            query_parts.append(parsed["date_phrases"][0])
        
        return " ".join(query_parts)


# Example usage
if __name__ == "__main__":
    parser = NLPParser()
    
    examples = [
        "Find AI meetups in Boston this weekend",
        "Python conferences in San Francisco in December",
        "Hackathons in NYC next month",
        "Machine learning workshops in London",
    ]
    
    for query in examples:
        print(f"\nQuery: {query}")
        result = parser.parse_query(query)
        print(f"  Topic: {result['topic']}")
        print(f"  Location: {result['location']}")
        print(f"  Date phrases: {result['date_phrases']}")
        if result['date_range']:
            print(f"  Date range: {result['date_range']['start'].date()} to {result['date_range']['end'].date()}")
        search_q = parser.build_search_query(result)
        print(f"  Search query: {search_q}")

