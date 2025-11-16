# Architecture Documentation

Deep dive into the Event Concierge Agent's architecture.

## Overview

The Event Concierge is a **pure NLP + web scraping system** that finds events without using LLM APIs. It combines classical NLP techniques with structured data extraction to understand user queries and discover relevant events.

## High-Level Flow

```
┌─────────────────┐
│  User Query     │  "Find AI meetups in Boston this weekend"
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  NLP Parser     │  Extracts: topic="AI meetups"
│  (spaCy)        │            location="Boston"
└────────┬────────┘            dates=["this weekend"]
         │
         ▼
┌─────────────────┐
│ Query Builder   │  Builds: "AI meetups events Boston this weekend"
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Search Client   │  Calls SerpAPI → Returns candidate URLs
│  (SerpAPI)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Web Scraper     │  For each URL:
│ (BeautifulSoup) │  1. Fetch HTML
└────────┬────────┘  2. Extract JSON-LD (schema.org/Event)
         │           3. Fallback to heuristics
         ▼
┌─────────────────┐
│ Event Extractor │  Normalizes to standard format
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Filter & Clean  │  • Remove past events
│                 │  • Deduplicate
└────────┬────────┘  • Validate data
         │
         ▼
┌─────────────────┐
│ Structured      │  JSON with title, date, location,
│ Events List     │  register_url, etc.
└─────────────────┘
```

## Components

### 1. NLP Parser (`nlp_parser.py`)

**Purpose:** Convert natural language to structured slots

**Technology:** spaCy (en_core_web_sm model)

**Key Functions:**
- Named Entity Recognition (NER) for locations and dates
- Token filtering for topic extraction
- Date normalization with dateparser

**Example:**
```python
Input:  "Find AI meetups in Boston this weekend"
Output: {
  "intent": "find_events",
  "topic": "AI meetups",
  "location": "Boston",
  "date_phrases": ["this weekend"],
  "parsed_dates": [datetime(2025, 11, 20)],
  "date_range": {"start": ..., "end": ...}
}
```

**How it works:**
1. Parse text with spaCy → get Doc object with linguistic annotations
2. Extract entities:
   - `GPE`, `LOC`, `FAC` labels → locations
   - `DATE`, `TIME` labels → time expressions
3. Remove stop words and entity tokens → topic keywords
4. Use dateparser to normalize date phrases
5. Compute date ranges for search context

### 2. Search Client (`search_client.py`)

**Purpose:** Bridge to the internet via search APIs

**Technology:** SerpAPI (wraps Google, Bing, DuckDuckGo)

**Key Functions:**
- Build search queries from structured slots
- Call search API and parse results
- Return candidate URLs with snippets

**Example:**
```python
Input:  "AI meetups events Boston this weekend"
Output: [
  {
    "title": "Boston AI Meetup Group",
    "url": "https://meetup.com/boston-ai",
    "snippet": "Join us for AI discussions..."
  },
  ...
]
```

**Why SerpAPI?**
- No need to maintain search infrastructure
- Access to multiple search engines
- Clean, structured JSON responses
- Free tier available (100 searches/month)

### 3. Event Scraper (`event_scraper.py`)

**Purpose:** Extract structured event data from HTML pages

**Technology:** BeautifulSoup + lxml parser

**Strategy:**
1. **Primary:** JSON-LD extraction (schema.org/Event)
2. **Fallback:** Heuristic-based extraction

**JSON-LD Extraction:**

Many event platforms embed structured data:
```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Event",
  "name": "Boston AI Meetup",
  "startDate": "2025-11-20T18:00:00",
  "location": {
    "@type": "Place",
    "name": "Boston Convention Center"
  },
  "offers": {
    "url": "https://example.com/register"
  }
}
</script>
```

This is gold! We parse it and extract:
- `name` → title
- `startDate`/`endDate` → dates
- `location` → location
- `offers.url` → registration link
- `organizer` → organizer info

**Heuristic Extraction:**

When no JSON-LD exists:
1. Find title from `<h1>` or `<title>`
2. Search for registration links (text matching "register", "RSVP", etc.)
3. Extract dates using dateparser on relevant text sections
4. Look for location in sections labeled "where", "venue", etc.

### 4. Event Finder (`event_finder.py`)

**Purpose:** Main orchestrator - glues everything together

**Key Functions:**
- `find_events(query)` - Natural language interface
- `search_events(topic, location, date)` - Structured interface
- Filtering and deduplication
- Error handling and logging

**Pipeline:**
1. Parse query → structured slots
2. Build search query
3. Search web → get URLs
4. For each URL:
   - Fetch HTML
   - Extract events
   - Add metadata
5. Filter (remove past, invalid)
6. Deduplicate (same title/URL)
7. Return top N events

### 5. FastAPI App (`app.py`)

**Purpose:** REST API web service

**Endpoints:**
- `GET /` - API info
- `GET /health` - Health check
- `POST /events` - Natural language search
- `POST /events/search` - Structured search

**Features:**
- CORS enabled for frontend access
- Pydantic models for validation
- Interactive docs (Swagger UI, ReDoc)
- Error handling with appropriate status codes

## Data Flow

### Request Flow

```
HTTP Request
    │
    ▼
FastAPI Router
    │
    ▼
Request Validation (Pydantic)
    │
    ▼
EventFinder.find_events()
    │
    ├─► NLPParser.parse_query()
    │   └─► Extract slots
    │
    ├─► SearchClient.search()
    │   └─► Call SerpAPI
    │
    ├─► EventScraper.extract_events()
    │   ├─► Fetch HTML
    │   ├─► Parse JSON-LD
    │   └─► Extract events
    │
    ├─► Filter & Clean
    │   ├─► Remove past events
    │   ├─► Validate required fields
    │   └─► Deduplicate
    │
    └─► Return events
        │
        ▼
Response Serialization (Pydantic)
    │
    ▼
HTTP Response (JSON)
```

### Data Models

**Parsed Query:**
```python
{
  "intent": str,
  "topic": str,
  "location": str | None,
  "date_phrases": List[str],
  "parsed_dates": List[datetime],
  "date_range": {"start": datetime, "end": datetime} | None
}
```

**Search Result:**
```python
{
  "title": str,
  "url": str,
  "snippet": str,
  "position": int
}
```

**Event:**
```python
{
  "title": str,
  "description": str | None,
  "start_date": str | None,  # ISO 8601
  "end_date": str | None,
  "location": str | None,
  "register_url": str | None,
  "image_url": str | None,
  "organizer": str | None,
  "source_url": str | None,
  "search_snippet": str | None
}
```

## Design Decisions

### Why not use an LLM?

**Pros of our approach:**
- ✅ **Lower cost** - No API fees per query
- ✅ **Faster** - No LLM inference latency
- ✅ **More reliable** - Deterministic parsing
- ✅ **Privacy** - No data sent to LLM providers
- ✅ **Learning** - Understand NLP fundamentals

**When you'd want an LLM:**
- Complex, ambiguous queries
- Multi-turn conversations
- Summarization of event descriptions
- Personalized recommendations

### Why spaCy over regex?

spaCy provides:
- Pre-trained NER models
- Part-of-speech tagging
- Dependency parsing
- Language-aware tokenization

Better than regex for natural language.

### Why JSON-LD first?

JSON-LD (schema.org) is:
- **Standardized** - Common format across sites
- **Reliable** - Structured data meant for machines
- **Complete** - Contains all event fields
- **Easy to parse** - Just JSON

Heuristics are a fallback for sites without it.

### Why SerpAPI?

Alternatives considered:
- **Direct scraping Google** - Against TOS, unreliable
- **DuckDuckGo HTML** - Limited, no API
- **Custom search engine** - Requires setup
- **SerpAPI** - ✅ Clean API, multiple engines, free tier

## Scalability Considerations

### Current Limitations

1. **Sequential scraping** - Scrapes one URL at a time
2. **No caching** - Same query scrapes again
3. **No rate limiting** - Could hit API limits
4. **Simple deduplication** - Exact match only

### How to Scale

**1. Concurrent Scraping:**
```python
import asyncio
import aiohttp

async def scrape_concurrent(urls):
    async with aiohttp.ClientSession() as session:
        tasks = [scrape_url(session, url) for url in urls]
        return await asyncio.gather(*tasks)
```

**2. Add Caching:**
```python
import redis
from functools import lru_cache

# In-memory cache
@lru_cache(maxsize=100)
def find_events_cached(query):
    return find_events(query)

# Redis cache for multiple servers
cache = redis.Redis()
cache.setex(query_key, 3600, json.dumps(events))
```

**3. Database Storage:**
```python
# Store events in PostgreSQL
# Enables:
# - Historical data
# - Advanced filtering
# - Analytics
# - Deduplication across queries
```

**4. Message Queue for Scraping:**
```python
# Use Celery + Redis/RabbitMQ
@celery.task
def scrape_and_store(url):
    events = scraper.extract_events(url)
    db.store_events(events)
```

**5. Better Ranking:**
```python
# Score events by:
# - Date proximity to query date
# - Location match confidence
# - Source reliability
# - Popularity signals
```

## Error Handling

### Network Errors

- Timeouts on slow sites → Skip and continue
- DNS failures → Skip URL
- HTTP errors → Log and skip

### Parsing Errors

- Invalid JSON-LD → Fall back to heuristics
- Missing required fields → Filter out
- Unparseable dates → Keep as string

### API Errors

- Rate limit exceeded → Return cached results or error
- Invalid API key → Clear error message
- No results → Return empty list with explanation

## Security Considerations

### Input Validation

- Limit query length (prevent abuse)
- Sanitize before logging (no PII)
- Validate URL schemes (http/https only)

### Output Sanitization

- Escape HTML in event descriptions
- Validate URLs before returning
- Limit response size

### API Key Protection

- Never expose in client code
- Use environment variables
- Rotate periodically
- Monitor usage

## Testing Strategy

### Unit Tests

```python
# Test individual components
def test_nlp_parser():
    parser = NLPParser()
    result = parser.parse_query("Find AI meetups in Boston")
    assert result["topic"] == "AI meetups"
    assert result["location"] == "Boston"

def test_event_scraper():
    scraper = EventScraper()
    html = """<script type="application/ld+json">...</script>"""
    events = scraper.extract_events("http://test.com", html)
    assert len(events) > 0
```

### Integration Tests

```python
# Test full pipeline
def test_find_events():
    finder = EventFinder()
    events = finder.find_events("Find Python meetups in SF")
    assert len(events) > 0
    assert all(e.get("title") for e in events)
```

### API Tests

```python
# Test HTTP endpoints
def test_events_endpoint(client):
    response = client.post("/events", json={"text": "Find events"})
    assert response.status_code == 200
    assert "events" in response.json()
```

## Monitoring & Observability

### Metrics to Track

- Query parsing success rate
- Search API latency
- Scraping success rate per URL
- Average events found per query
- Response time percentiles (p50, p95, p99)

### Logging

```python
import logging

logger.info(f"Query: {query}")
logger.info(f"Found {len(events)} events")
logger.warning(f"Failed to scrape {url}: {error}")
logger.error(f"Search API error: {error}")
```

### Health Checks

The `/health` endpoint reports:
- Component availability
- API key configuration
- Recent error rates

## Future Enhancements

### 1. Event Database
Store scraped events for:
- Instant results for popular queries
- Historical trending
- Better deduplication

### 2. User Preferences
- Save favorite topics/locations
- Notification for new events
- Personalized recommendations

### 3. Multi-modal Search
- Search by image (event poster)
- Voice queries
- Calendar integration

### 4. Advanced NLP
- Intent classification (find vs compare vs recommend)
- Slot filling with dialog
- Entity disambiguation

### 5. Site-Specific Scrapers
Custom extractors for popular platforms:
- Meetup.com
- Eventbrite
- Luma
- lu.ma
- University event pages

### 6. Ranking & Relevance
- ML-based ranking model
- Popularity signals
- User feedback loop
- A/B testing

## Conclusion

This architecture demonstrates that you don't always need an LLM to build intelligent systems. By combining:

- **Classical NLP** (spaCy, dateparser)
- **Web APIs** (search)
- **Structured data** (JSON-LD)
- **Heuristics** (smart fallbacks)

...we built a practical, working event discovery agent that:
- ✅ Understands natural language
- ✅ Searches the web intelligently
- ✅ Extracts structured data
- ✅ Returns actionable results

Perfect for learning AI engineering fundamentals!

