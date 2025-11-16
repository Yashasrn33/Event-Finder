"""
Event Scraper - Extracts structured event data from web pages.

Uses BeautifulSoup for HTML parsing and prioritizes JSON-LD structured data.
Falls back to heuristic-based extraction when structured data isn't available.
"""

import json
import re
import requests
import dateparser
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse
from datetime import datetime


class EventScraper:
    """Scrapes and extracts structured event information from web pages."""
    
    def __init__(self, timeout: int = 15):
        """
        Initialize scraper.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                         "AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/119.0.0.0 Safari/537.36"
        }
    
    def fetch_html(self, url: str) -> Optional[str]:
        """
        Fetch HTML content from URL.
        
        Args:
            url: Web page URL
        
        Returns:
            HTML string or None if failed
        """
        try:
            response = requests.get(
                url,
                timeout=self.timeout,
                headers=self.headers,
                allow_redirects=True
            )
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Failed to fetch {url}: {e}")
            return None
    
    def extract_events(self, url: str, html: Optional[str] = None) -> List[Dict]:
        """
        Extract event data from a web page.
        
        Args:
            url: Page URL
            html: Optional pre-fetched HTML content
        
        Returns:
            List of event dictionaries
        """
        if html is None:
            html = self.fetch_html(url)
        
        if not html:
            return []
        
        soup = BeautifulSoup(html, "lxml")
        
        # Try JSON-LD first (most reliable)
        events = self._extract_jsonld_events(soup, url)
        
        # If no JSON-LD, try heuristic extraction
        if not events:
            events = self._extract_heuristic_events(soup, url)
        
        return events
    
    def _extract_jsonld_events(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """
        Extract events from JSON-LD structured data (schema.org/Event).
        
        This is the gold standard - many event sites use this format.
        """
        events = []
        
        # Find all JSON-LD script tags
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)
            except (json.JSONDecodeError, TypeError):
                continue
            
            # Handle both single objects and lists
            candidates = data if isinstance(data, list) else [data]
            
            for item in candidates:
                if not isinstance(item, dict):
                    continue
                
                # Check if this is an Event
                item_type = item.get("@type", "")
                if item_type == "Event" or (isinstance(item_type, list) and "Event" in item_type):
                    event = self._parse_jsonld_event(item, base_url)
                    if event:
                        events.append(event)
        
        return events
    
    def _parse_jsonld_event(self, data: Dict, base_url: str) -> Optional[Dict]:
        """Parse a single JSON-LD Event object into our standard format."""
        event = {
            "title": data.get("name", ""),
            "description": data.get("description", ""),
            "start_date": self._normalize_date(data.get("startDate")),
            "end_date": self._normalize_date(data.get("endDate")),
            "location": None,
            "register_url": None,
            "image_url": None,
            "organizer": None
        }
        
        # Parse location
        location = data.get("location")
        if location:
            event["location"] = self._parse_location(location)
        
        # Parse registration URL
        # Check offers first
        offers = data.get("offers")
        if offers:
            if isinstance(offers, dict):
                event["register_url"] = offers.get("url")
            elif isinstance(offers, list) and len(offers) > 0:
                event["register_url"] = offers[0].get("url")
        
        # Fall back to event URL
        if not event["register_url"]:
            event["register_url"] = data.get("url")
        
        # Make URL absolute
        if event["register_url"]:
            event["register_url"] = urljoin(base_url, event["register_url"])
        else:
            event["register_url"] = base_url
        
        # Parse image
        image = data.get("image")
        if image:
            if isinstance(image, str):
                event["image_url"] = image
            elif isinstance(image, dict):
                event["image_url"] = image.get("url")
            elif isinstance(image, list) and len(image) > 0:
                event["image_url"] = image[0] if isinstance(image[0], str) else image[0].get("url")
        
        # Parse organizer
        organizer = data.get("organizer")
        if organizer:
            if isinstance(organizer, dict):
                event["organizer"] = organizer.get("name")
            elif isinstance(organizer, str):
                event["organizer"] = organizer
        
        return event if event["title"] else None
    
    def _parse_location(self, location) -> Optional[str]:
        """Parse location from various JSON-LD formats."""
        if isinstance(location, str):
            return location
        
        if isinstance(location, dict):
            # Try different location formats
            if location.get("name"):
                return location["name"]
            
            address = location.get("address")
            if isinstance(address, str):
                return address
            elif isinstance(address, dict):
                # PostalAddress format
                parts = []
                for field in ["streetAddress", "addressLocality", "addressRegion", "postalCode"]:
                    if address.get(field):
                        parts.append(address[field])
                return ", ".join(parts) if parts else None
        
        return None
    
    def _normalize_date(self, date_str: Optional[str]) -> Optional[str]:
        """Normalize date string to ISO format."""
        if not date_str:
            return None
        
        # Already ISO format
        if isinstance(date_str, str) and re.match(r'\d{4}-\d{2}-\d{2}', date_str):
            return date_str
        
        # Try parsing with dateparser
        parsed = dateparser.parse(date_str)
        if parsed:
            return parsed.isoformat()
        
        return date_str
    
    def _extract_heuristic_events(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """
        Fall back to heuristic extraction when no structured data is available.
        
        This is less reliable but better than nothing.
        """
        events = []
        
        # Try to find registration link
        register_url = self._find_register_link(soup, base_url)
        
        # Extract title from h1 or title tag
        title = None
        h1_tag = soup.find("h1")
        if h1_tag:
            title = h1_tag.get_text(strip=True)
        else:
            title_tag = soup.find("title")
            if title_tag:
                title = title_tag.get_text(strip=True)
        
        if not title:
            # Use URL as last resort
            parsed_url = urlparse(base_url)
            title = parsed_url.netloc
        
        # Try to extract dates from text
        dates = self._extract_dates_from_text(soup)
        start_date = dates[0] if len(dates) > 0 else None
        end_date = dates[1] if len(dates) > 1 else None
        
        # Try to extract location
        location = self._extract_location_from_text(soup)
        
        event = {
            "title": title,
            "description": None,
            "start_date": start_date,
            "end_date": end_date,
            "location": location,
            "register_url": register_url or base_url,
            "image_url": None,
            "organizer": None
        }
        
        events.append(event)
        return events
    
    def _find_register_link(self, soup: BeautifulSoup, base_url: str) -> Optional[str]:
        """Find registration/RSVP link using heuristics."""
        keywords = ["register", "rsvp", "tickets", "sign up", "join", "attend", "buy ticket"]
        
        # Search for links with relevant text
        for link in soup.find_all("a", href=True):
            text = link.get_text(strip=True).lower()
            
            for keyword in keywords:
                if keyword in text:
                    url = link["href"]
                    return urljoin(base_url, url)
        
        # Check buttons
        for button in soup.find_all("button"):
            text = button.get_text(strip=True).lower()
            for keyword in keywords:
                if keyword in text:
                    # Try to find onclick or parent link
                    parent_link = button.find_parent("a", href=True)
                    if parent_link:
                        return urljoin(base_url, parent_link["href"])
        
        return None
    
    def _extract_dates_from_text(self, soup: BeautifulSoup) -> List[str]:
        """Extract dates from page text using dateparser."""
        # Look for date-related sections
        date_keywords = ["date", "when", "time", "schedule"]
        date_texts = []
        
        # Search for elements containing date keywords
        for keyword in date_keywords:
            elements = soup.find_all(
                text=re.compile(keyword, re.IGNORECASE),
                limit=5
            )
            for elem in elements:
                if elem.parent:
                    # Limit text length to avoid recursion errors in dateparser
                    text = elem.parent.get_text(strip=True)
                    # Take first 300 characters to avoid recursion issues
                    date_texts.append(text[:300])
        
        # Also check common date containers
        for tag in ["time", "span", "div", "p"]:
            for elem in soup.find_all(tag, class_=re.compile("date|time", re.IGNORECASE), limit=5):
                # Limit text length and strip whitespace
                text = elem.get_text(strip=True)
                if text:
                    # Take first 300 characters to avoid recursion issues
                    date_texts.append(text[:300])
        
        # Parse dates with error handling
        dates = []
        for text in date_texts:
            if not text or len(text) < 3:  # Skip very short text
                continue
            try:
                # Limit text to 200 chars for dateparser to avoid recursion
                text_to_parse = text[:200].strip()
                parsed = dateparser.parse(text_to_parse, settings={'PREFER_DATES_FROM': 'future'})
                if parsed:
                    dates.append(parsed.isoformat())
                    if len(dates) >= 2:
                        break
            except RecursionError:
                # Skip this text if it causes recursion error
                continue
            except Exception:
                # Skip on any other parsing error
                continue
        
        return dates
    
    def _extract_location_from_text(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract location from page text."""
        location_keywords = ["location", "where", "venue", "address"]
        
        for keyword in location_keywords:
            elements = soup.find_all(
                text=re.compile(keyword, re.IGNORECASE),
                limit=3
            )
            for elem in elements:
                if elem.parent:
                    text = elem.parent.get_text(strip=True)
                    # Simple heuristic: if it contains city-like patterns
                    if len(text) > 5 and len(text) < 200:
                        return text
        
        return None


# Example usage
if __name__ == "__main__":
    scraper = EventScraper()
    
    # Test with a known event page (Meetup usually has JSON-LD)
    test_urls = [
        "https://www.meetup.com/",  # Example - replace with actual event URL
    ]
    
    print("Event Scraper Test")
    print("=" * 60)
    
    for url in test_urls:
        print(f"\nScraping: {url}")
        events = scraper.extract_events(url)
        
        if events:
            print(f"Found {len(events)} event(s):")
            for event in events:
                print(f"\n  Title: {event['title']}")
                print(f"  Date: {event['start_date']}")
                print(f"  Location: {event['location']}")
                print(f"  Register: {event['register_url']}")
        else:
            print("  No events found")

