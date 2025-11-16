"""
FastAPI Web Service - REST API for the Event Concierge Agent.

Provides endpoints to find events from natural language queries.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import os
from dotenv import load_dotenv

from event_finder import EventFinder

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Event Concierge API",
    description="Find events from natural language queries using NLP + web scraping",
    version="1.0.0"
)

# Add CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize event finder (reuse across requests)
try:
    event_finder = EventFinder(
        search_api_key=os.environ.get("SERP_API_KEY"),
        search_engine=os.environ.get("SEARCH_ENGINE", "google"),
        max_search_results=int(os.environ.get("MAX_SEARCH_RESULTS", "10"))
    )
except Exception as e:
    print(f"Warning: Failed to initialize EventFinder: {e}")
    print("Make sure SERP_API_KEY is set in .env file")
    event_finder = None


# Pydantic models for request/response
class EventQuery(BaseModel):
    """Natural language event search query."""
    text: str = Field(..., description="Natural language query like 'Find AI meetups in Boston this weekend'")
    max_events: int = Field(10, ge=1, le=50, description="Maximum number of events to return")
    filter_past: bool = Field(True, description="Filter out past events")


class StructuredEventQuery(BaseModel):
    """Structured event search parameters."""
    topic: str = Field(..., description="Event topic (e.g., 'AI meetups', 'Python conferences')")
    location: Optional[str] = Field(None, description="City or region")
    date_phrase: Optional[str] = Field(None, description="Time phrase (e.g., 'this weekend', 'December')")
    max_events: int = Field(10, ge=1, le=50, description="Maximum number of events to return")


class Event(BaseModel):
    """Structured event data."""
    title: str
    description: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    location: Optional[str] = None
    register_url: Optional[str] = None
    image_url: Optional[str] = None
    organizer: Optional[str] = None
    source_url: Optional[str] = None
    search_snippet: Optional[str] = None


class EventResponse(BaseModel):
    """Response containing list of events."""
    query: str
    events: List[Event]
    count: int


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    components: dict


# API Endpoints

@app.get("/", response_model=dict)
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Event Concierge API",
        "version": "1.0.0",
        "description": "Find events from natural language queries",
        "endpoints": {
            "POST /events": "Find events from natural language query",
            "POST /events/search": "Find events with structured parameters",
            "GET /health": "Health check"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    components = {
        "nlp_parser": True,
        "search_client": event_finder is not None and hasattr(event_finder, 'search_client'),
        "scraper": event_finder is not None and hasattr(event_finder, 'scraper'),
        "api_key_configured": bool(os.environ.get("SERP_API_KEY"))
    }
    
    status = "healthy" if all(components.values()) else "degraded"
    
    return HealthResponse(
        status=status,
        version="1.0.0",
        components=components
    )


@app.post("/events", response_model=EventResponse)
async def find_events(query: EventQuery):
    """
    Find events from a natural language query.
    
    Example request:
    ```json
    {
        "text": "Find AI meetups in Boston this weekend",
        "max_events": 10,
        "filter_past": true
    }
    ```
    """
    if event_finder is None:
        raise HTTPException(
            status_code=503,
            detail="Service not available. Check SERP_API_KEY configuration."
        )
    
    try:
        events = event_finder.find_events(
            query.text,
            max_events=query.max_events,
            filter_past=query.filter_past
        )
        
        return EventResponse(
            query=query.text,
            events=[Event(**event) for event in events],
            count=len(events)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error finding events: {str(e)}"
        )


@app.post("/events/search", response_model=EventResponse)
async def search_events(query: StructuredEventQuery):
    """
    Find events using structured parameters.
    
    Example request:
    ```json
    {
        "topic": "AI meetups",
        "location": "Boston",
        "date_phrase": "this weekend",
        "max_events": 10
    }
    ```
    """
    if event_finder is None:
        raise HTTPException(
            status_code=503,
            detail="Service not available. Check SERP_API_KEY configuration."
        )
    
    try:
        events = event_finder.search_events(
            topic=query.topic,
            location=query.location,
            date_phrase=query.date_phrase,
            max_events=query.max_events
        )
        
        # Build query string for response
        query_parts = [query.topic]
        if query.location:
            query_parts.append(f"in {query.location}")
        if query.date_phrase:
            query_parts.append(query.date_phrase)
        query_str = " ".join(query_parts)
        
        return EventResponse(
            query=query_str,
            events=[Event(**event) for event in events],
            count=len(events)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching events: {str(e)}"
        )


# Run the server
if __name__ == "__main__":
    import uvicorn
    
    # Check for API key
    if not os.environ.get("SERP_API_KEY"):
        print("\n" + "="*80)
        print("WARNING: SERP_API_KEY not found in environment!")
        print("="*80)
        print("\nThe API will start but event search will not work.")
        print("Please set SERP_API_KEY in your .env file.")
        print("Get a free key at: https://serpapi.com/")
        print("\n" + "="*80 + "\n")
    
    # Start server
    print("\n🚀 Starting Event Concierge API...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API docs at: http://localhost:8000/docs")
    print("📖 ReDoc at: http://localhost:8000/redoc\n")
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )

