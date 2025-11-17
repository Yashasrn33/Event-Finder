"""
Smart Event Extractor using Hugging Face QA Models

Extracts structured event data from messy HTML using question-answering approach.
"""

import warnings
warnings.filterwarnings('ignore')

from typing import Dict, List, Optional
from transformers import pipeline
import torch
from bs4 import BeautifulSoup
from dateparser import parse as parse_date
import re


class SmartEventExtractor:
    """
    Extract event information from HTML using QA models.
    
    Falls back through multiple strategies:
    1. JSON-LD (most reliable)
    2. QA-based extraction
    3. Heuristics
    """
    
    def __init__(
        self,
        qa_model: str = "distilbert-base-cased-distilled-squad",
        use_gpu: bool = torch.cuda.is_available()
    ):
        """Initialize QA model for extraction."""
        self.device = 0 if use_gpu and torch.cuda.is_available() else -1
        
        print("Loading QA model for smart extraction...")
        self.qa_pipeline = pipeline(
            "question-answering",
            model=qa_model,
            device=self.device
        )
        print("✓ QA model loaded")
    
    def extract_field_with_qa(
        self,
        question: str,
        context: str,
        confidence_threshold: float = 0.05
    ) -> Optional[str]:
        """
        Extract a specific field using QA model.
        
        Args:
            question: Question to ask
            context: Text context to search in
            confidence_threshold: Minimum confidence to accept answer
        
        Returns:
            Extracted answer or None
        """
        # Truncate context if too long (QA models have token limits)
        max_length = 4000
        if len(context) > max_length:
            # Try to keep relevant parts (near date keywords, location keywords, etc.)
            context = context[:max_length]
        
        try:
            result = self.qa_pipeline(
                question=question,
                context=context,
                max_answer_len=100
            )
            
            if result["score"] >= confidence_threshold:
                answer = result["answer"].strip()
                # Clean up the answer
                answer = re.sub(r'\s+', ' ', answer)
                return answer if answer else None
        except Exception as e:
            print(f"  QA extraction failed: {e}")
        
        return None
    
    def extract_from_text(
        self,
        page_text: str,
        fallback_url: str = None
    ) -> Dict:
        """
        Extract event fields from page text using QA model.
        
        Args:
            page_text: Plain text content from HTML
            fallback_url: URL to use if no registration link found
        
        Returns:
            Event dictionary
        """
        print("  → Extracting with QA model...")
        
        # Ask specific questions
        title = self.extract_field_with_qa(
            "What is the name of the event or meetup?",
            page_text
        )
        
        date = self.extract_field_with_qa(
            "When does the event take place? What is the date and time?",
            page_text
        )
        
        location = self.extract_field_with_qa(
            "Where does the event take place? What is the location or venue?",
            page_text
        )
        
        description = self.extract_field_with_qa(
            "What is this event about? What will happen?",
            page_text
        )
        
        organizer = self.extract_field_with_qa(
            "Who is organizing this event?",
            page_text
        )
        
        # Try to extract registration info
        reg_info = self.extract_field_with_qa(
            "How can someone register or sign up for this event?",
            page_text
        )
        
        # Parse date if found
        start_date = None
        if date:
            parsed = parse_date(date, settings={'PREFER_DATES_FROM': 'future'})
            if parsed:
                start_date = parsed.isoformat()
        
        event = {
            "title": title,
            "description": description,
            "start_date": start_date,
            "end_date": None,
            "location": location,
            "register_url": fallback_url,
            "organizer": organizer,
            "extraction_method": "qa_model"
        }
        
        return event
    
    def extract_from_html(
        self,
        html: str,
        url: str
    ) -> List[Dict]:
        """
        Extract events from HTML using multiple strategies.
        
        Args:
            html: HTML content
            url: Source URL
        
        Returns:
            List of event dictionaries
        """
        soup = BeautifulSoup(html, "lxml")
        
        # Strategy 1: JSON-LD (most reliable)
        events = self._extract_jsonld(soup, url)
        if events:
            print("  ✓ Found JSON-LD structured data")
            return events
        
        # Strategy 2: QA-based extraction
        print("  No JSON-LD found, using QA model...")
        
        # Get main content text (skip nav, footer, etc.)
        main_text = self._get_main_content(soup)
        
        if len(main_text) > 100:
            event = self.extract_from_text(main_text, url)
            if event.get("title"):
                return [event]
        
        # Strategy 3: Heuristics (fallback)
        print("  QA extraction incomplete, using heuristics...")
        return self._extract_heuristic(soup, url)
    
    def _get_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main content text, filtering out nav/footer/etc."""
        # Remove script, style, nav, footer
        for element in soup(["script", "style", "nav", "footer", "header"]):
            element.decompose()
        
        # Try to find main content area
        main = soup.find("main") or soup.find("article") or soup.find("div", class_=re.compile("content|main", re.I))
        
        if main:
            text = main.get_text(separator=" ", strip=True)
        else:
            text = soup.get_text(separator=" ", strip=True)
        
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text
    
    def _extract_jsonld(self, soup: BeautifulSoup, url: str) -> List[Dict]:
        """Extract events from JSON-LD structured data."""
        import json
        
        events = []
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)
                candidates = data if isinstance(data, list) else [data]
                
                for item in candidates:
                    if not isinstance(item, dict):
                        continue
                    
                    if item.get("@type") in ("Event", ["Event"]):
                        event = self._parse_jsonld_event(item, url)
                        if event:
                            events.append(event)
            except Exception:
                continue
        
        return events
    
    def _parse_jsonld_event(self, data: Dict, base_url: str) -> Optional[Dict]:
        """Parse a JSON-LD Event object."""
        from urllib.parse import urljoin
        
        event = {
            "title": data.get("name", ""),
            "description": data.get("description", ""),
            "start_date": data.get("startDate"),
            "end_date": data.get("endDate"),
            "location": None,
            "register_url": None,
            "organizer": None,
            "extraction_method": "jsonld"
        }
        
         # Parse location
        location = data.get("location")
        if location:
            event["location"] = self._format_location(location)
        
        # Parse organizer
        organizer = data.get("organizer")
        if organizer:
            if isinstance(organizer, dict):
                event["organizer"] = organizer.get("name")
            elif isinstance(organizer, str):
                event["organizer"] = organizer
        
        # Parse registration URL
        offers = data.get("offers")
        if offers:
            if isinstance(offers, dict):
                event["register_url"] = offers.get("url")
            elif isinstance(offers, list) and len(offers) > 0:
                event["register_url"] = offers[0].get("url")
        
        if not event["register_url"]:
            event["register_url"] = data.get("url")
        
        if event["register_url"]:
            event["register_url"] = urljoin(base_url, event["register_url"])
        else:
            event["register_url"] = base_url
        
        return event if event["title"] else None
    

    def _format_location(self, location) -> Optional[str]:
        """Convert JSON-LD location structures to a readable string."""
        if isinstance(location, str):
            return location

        if isinstance(location, dict):
            if location.get("name"):
                return location["name"]

            address = location.get("address")
            if isinstance(address, str):
                return address
            if isinstance(address, dict):
                parts = []
                for field in ["streetAddress", "addressLocality", "addressRegion", "postalCode"]:
                    value = address.get(field)
                    if value:
                        parts.append(value)
                if parts:
                    return ", ".join(parts)
                # Fallback to country if nothing else
                if address.get("addressCountry"):
                    return address["addressCountry"]

        if isinstance(location, list):
            for item in location:
                formatted = self._format_location(item)
                if formatted:
                    return formatted

        return None

    def _extract_heuristic(self, soup: BeautifulSoup, url: str) -> List[Dict]:
        """Fallback heuristic extraction."""
        from urllib.parse import urljoin
        
        # Find title
        title = None
        h1 = soup.find("h1")
        if h1:
            title = h1.get_text(strip=True)
        else:
            title_tag = soup.find("title")
            if title_tag:
                title = title_tag.get_text(strip=True)
        
        # Find registration link
        register_url = None
        for link in soup.find_all("a", href=True):
            text = link.get_text(strip=True).lower()
            if any(kw in text for kw in ["register", "rsvp", "sign up", "tickets", "join"]):
                register_url = urljoin(url, link["href"])
                break
        
        event = {
            "title": title or url,
            "description": None,
            "start_date": None,
            "end_date": None,
            "location": None,
            "register_url": register_url or url,
            "organizer": None,
            "extraction_method": "heuristic"
        }
        
        return [event]


# Example usage
if __name__ == "__main__":
    print("\n" + "="*80)
    print("Smart Event Extractor Demo")
    print("="*80 + "\n")
    
    extractor = SmartEventExtractor()
    
    # Example HTML with no JSON-LD
    sample_html = """
    <html>
    <head><title>Boston AI Meetup - November 2025</title></head>
    <body>
        <main>
            <h1>Boston AI Meetup</h1>
            <p>Join us for an exciting discussion about artificial intelligence 
            and machine learning on November 20, 2025 at 6:00 PM.</p>
            <p>Location: Boston Convention Center, 415 Summer St, Boston, MA</p>
            <p>This event is organized by the Boston Tech Group.</p>
            <p>Topics include: deep learning, neural networks, and practical AI applications.</p>
            <a href="/register">Register here for free!</a>
        </main>
    </body>
    </html>
    """
    
    print("Extracting from sample HTML...\n")
    events = extractor.extract_from_html(sample_html, "https://example.com/event")
    
    if events:
        event = events[0]
        print("Extracted Event:")
        print(f"  Title: {event['title']}")
        print(f"  Date: {event['start_date']}")
        print(f"  Location: {event['location']}")
        print(f"  Organizer: {event['organizer']}")
        print(f"  Method: {event['extraction_method']}")
    else:
        print("No events extracted")

