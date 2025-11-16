"""
Configuration - Centralized configuration for the event finder.

Load settings from environment variables with sensible defaults.
"""

import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()


class Config:
    """Application configuration."""
    
    # Search API
    SERP_API_KEY = os.environ.get("SERP_API_KEY")
    SEARCH_ENGINE = os.environ.get("SEARCH_ENGINE", "google")  # google, bing, duckduckgo
    MAX_SEARCH_RESULTS = int(os.environ.get("MAX_SEARCH_RESULTS", "10"))
    
    # Scraper
    SCRAPER_TIMEOUT = int(os.environ.get("SCRAPER_TIMEOUT", "15"))
    USER_AGENT = os.environ.get(
        "USER_AGENT",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    )
    
    # Event Finder
    MAX_EVENTS_DEFAULT = int(os.environ.get("MAX_EVENTS_DEFAULT", "10"))
    FILTER_PAST_EVENTS = os.environ.get("FILTER_PAST_EVENTS", "true").lower() == "true"
    
    # API Server
    API_HOST = os.environ.get("API_HOST", "0.0.0.0")
    API_PORT = int(os.environ.get("API_PORT", "8000"))
    API_RELOAD = os.environ.get("API_RELOAD", "true").lower() == "true"
    
    # spaCy
    SPACY_MODEL = os.environ.get("SPACY_MODEL", "en_core_web_sm")
    
    @classmethod
    def validate(cls):
        """Validate required configuration."""
        errors = []
        
        if not cls.SERP_API_KEY:
            errors.append("SERP_API_KEY is required. Get a key at https://serpapi.com/")
        
        if cls.SEARCH_ENGINE not in ("google", "bing", "duckduckgo", "yahoo"):
            errors.append(f"Invalid SEARCH_ENGINE: {cls.SEARCH_ENGINE}")
        
        return errors
    
    @classmethod
    def print_config(cls):
        """Print current configuration (without sensitive data)."""
        print("\n" + "="*80)
        print("CONFIGURATION")
        print("="*80)
        print(f"Search Engine: {cls.SEARCH_ENGINE}")
        print(f"Max Search Results: {cls.MAX_SEARCH_RESULTS}")
        print(f"Scraper Timeout: {cls.SCRAPER_TIMEOUT}s")
        print(f"Max Events Default: {cls.MAX_EVENTS_DEFAULT}")
        print(f"Filter Past Events: {cls.FILTER_PAST_EVENTS}")
        print(f"API Host: {cls.API_HOST}")
        print(f"API Port: {cls.API_PORT}")
        print(f"spaCy Model: {cls.SPACY_MODEL}")
        print(f"API Key Configured: {'✓' if cls.SERP_API_KEY else '✗'}")
        print("="*80 + "\n")


if __name__ == "__main__":
    Config.print_config()
    
    errors = Config.validate()
    if errors:
        print("Configuration Errors:")
        for error in errors:
            print(f"  ❌ {error}")
    else:
        print("✅ Configuration is valid!")

