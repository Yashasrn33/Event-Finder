# API Documentation

Complete API reference for the Event Concierge Agent.

## Base URL

```
http://localhost:8000
```

## Endpoints

### 1. Root Endpoint

**GET /** 

Returns API information and available endpoints.

**Response:**
```json
{
  "name": "Event Concierge API",
  "version": "1.0.0",
  "description": "Find events from natural language queries",
  "endpoints": {
    "POST /events": "Find events from natural language query",
    "POST /events/search": "Find events with structured parameters",
    "GET /health": "Health check"
  }
}
```

---

### 2. Health Check

**GET /health**

Check API health and component status.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "components": {
    "nlp_parser": true,
    "search_client": true,
    "scraper": true,
    "api_key_configured": true
  }
}
```

---

### 3. Find Events (Natural Language)

**POST /events**

Find events using a natural language query.

**Request Body:**
```json
{
  "text": "Find AI meetups in Boston this weekend",
  "max_events": 10,
  "filter_past": true
}
```

**Parameters:**
- `text` (string, required): Natural language query
- `max_events` (integer, optional): Maximum number of events to return (1-50, default: 10)
- `filter_past` (boolean, optional): Filter out past events (default: true)

**Response:**
```json
{
  "query": "Find AI meetups in Boston this weekend",
  "count": 3,
  "events": [
    {
      "title": "Boston AI Meetup",
      "description": "Join us for an exciting AI discussion...",
      "start_date": "2025-11-20T18:00:00",
      "end_date": "2025-11-20T21:00:00",
      "location": "Boston, MA",
      "register_url": "https://example.com/register",
      "image_url": "https://example.com/image.jpg",
      "organizer": "Boston Tech Group",
      "source_url": "https://example.com/event",
      "search_snippet": "AI meetup happening this weekend..."
    }
  ]
}
```

**Example (curl):**
```bash
curl -X POST "http://localhost:8000/events" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Find Python conferences in San Francisco",
    "max_events": 5
  }'
```

**Example (Python):**
```python
import requests

response = requests.post(
    "http://localhost:8000/events",
    json={
        "text": "Find hackathons in NYC next month",
        "max_events": 10
    }
)

events = response.json()["events"]
for event in events:
    print(event["title"])
```

---

### 4. Search Events (Structured)

**POST /events/search**

Find events using structured parameters instead of natural language.

**Request Body:**
```json
{
  "topic": "AI meetups",
  "location": "Boston",
  "date_phrase": "this weekend",
  "max_events": 10
}
```

**Parameters:**
- `topic` (string, required): Event topic (e.g., "AI meetups", "Python conferences")
- `location` (string, optional): City or region
- `date_phrase` (string, optional): Time phrase (e.g., "this weekend", "December")
- `max_events` (integer, optional): Maximum number of events (1-50, default: 10)

**Response:**
Same format as `/events` endpoint.

**Example (curl):**
```bash
curl -X POST "http://localhost:8000/events/search" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Machine Learning workshops",
    "location": "Seattle",
    "date_phrase": "next month",
    "max_events": 5
  }'
```

---

## Response Format

### Event Object

All events returned follow this schema:

```typescript
{
  title: string;              // Event name (required)
  description: string | null; // Event description
  start_date: string | null;  // ISO 8601 format (e.g., "2025-11-20T18:00:00")
  end_date: string | null;    // ISO 8601 format
  location: string | null;    // Physical location or address
  register_url: string | null; // Registration/RSVP link
  image_url: string | null;   // Event image/banner
  organizer: string | null;   // Organizer name
  source_url: string | null;  // Original page URL
  search_snippet: string | null; // Search result snippet
}
```

---

## Error Responses

### 400 Bad Request

Invalid request parameters.

```json
{
  "detail": "Validation error message"
}
```

### 500 Internal Server Error

Server-side error during processing.

```json
{
  "detail": "Error finding events: specific error message"
}
```

### 503 Service Unavailable

Service not properly configured (e.g., missing API key).

```json
{
  "detail": "Service not available. Check SERP_API_KEY configuration."
}
```

---

## Interactive Documentation

The API includes interactive documentation powered by Swagger UI and ReDoc:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

These interfaces allow you to:
- Browse all endpoints
- View request/response schemas
- Test API calls directly in the browser
- Download OpenAPI specification

---

## Rate Limits

Rate limits depend on your SerpAPI plan:

- **Free tier:** 100 searches/month
- **Paid tiers:** Higher limits based on plan

The Event Concierge makes approximately 1 search request per query.

---

## Best Practices

### 1. Specific Queries

✅ Good:
- "Find Python conferences in San Francisco in December"
- "AI meetups in Boston this weekend"

❌ Too vague:
- "Events"
- "Find stuff"

### 2. Known Locations

Use well-known cities for best results:
- Boston, San Francisco, New York, Seattle, London, etc.

### 3. Reasonable Time Frames

- "this weekend" → good
- "next month" → good
- "in 2027" → may have limited results

### 4. Popular Topics

Events about technology, business, and education typically have better coverage than niche topics.

---

## Example Queries

### Technology Events
```json
{"text": "Find AI conferences in San Francisco"}
{"text": "Python meetups in NYC this month"}
{"text": "Hackathons in Seattle"}
{"text": "Web development workshops in Austin"}
```

### By Time Frame
```json
{"text": "Tech events in Boston this weekend"}
{"text": "Machine learning meetups next month"}
{"text": "Startup events in SF in December"}
```

### By Format
```json
{"text": "Online web3 conferences"}
{"text": "In-person blockchain meetups in Miami"}
```

---

## SDK Examples

### Python

```python
import requests

class EventConciergeclient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def find_events(self, query, max_events=10):
        response = requests.post(
            f"{self.base_url}/events",
            json={"text": query, "max_events": max_events}
        )
        response.raise_for_status()
        return response.json()["events"]

# Usage
client = EventConciergeClient()
events = client.find_events("Find AI meetups in Boston")
```

### JavaScript

```javascript
async function findEvents(query, maxEvents = 10) {
  const response = await fetch('http://localhost:8000/events', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      text: query,
      max_events: maxEvents
    })
  });
  
  const data = await response.json();
  return data.events;
}

// Usage
const events = await findEvents('Find Python conferences in SF');
```

### cURL

```bash
# Simple query
curl -X POST "http://localhost:8000/events" \
  -H "Content-Type: application/json" \
  -d '{"text": "Find hackathons in NYC"}'

# With options
curl -X POST "http://localhost:8000/events" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Find AI meetups in Boston",
    "max_events": 5,
    "filter_past": true
  }' | jq
```

---

## Troubleshooting

### No events found

**Possible causes:**
1. Too specific query → Try broader topics
2. Uncommon location → Use major cities
3. Far future date → Limit to next few months

### Slow responses

**Possible causes:**
1. Many search results being scraped
2. Slow event websites
3. Network issues

**Solutions:**
- Reduce `max_events` parameter
- Use more specific queries (fewer results to scrape)

### API key errors

**Error:** `Service not available. Check SERP_API_KEY configuration.`

**Solution:** 
1. Check `.env` file exists
2. Verify `SERP_API_KEY` is set
3. Restart the API server

---

## Support

For issues or questions:
1. Check the [README.md](README.md)
2. See [QUICKSTART.md](QUICKSTART.md)
3. Review example scripts in the repository

