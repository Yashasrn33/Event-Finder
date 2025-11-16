"""
Enhanced FastAPI Web Service with Hugging Face Models

Provides both classic and HF-enhanced event finding endpoints.
"""

from fastapi import FastAPI, HTTPException, Query as QueryParam
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import os
from dotenv import load_dotenv

from event_finder import EventFinder
from event_finder_enhanced import EnhancedEventFinder

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Enhanced Event Concierge API",
    description="Find events using NLP + HF transformers + web scraping (No LLM APIs!)",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize finders
try:
    # Classic finder (fallback)
    classic_finder = EventFinder(
        search_api_key=os.environ.get("SERP_API_KEY"),
        search_engine=os.environ.get("SEARCH_ENGINE", "google")
    )
    
    # Enhanced finder with HF models
    use_gpu = os.environ.get("USE_GPU", "false").lower() == "true"
    enhanced_finder = EnhancedEventFinder(
        search_api_key=os.environ.get("SERP_API_KEY"),
        use_gpu=use_gpu,
        search_engine=os.environ.get("SEARCH_ENGINE", "google")
    )
    
    finders_available = True
except Exception as e:
    print(f"Warning: Failed to initialize finders: {e}")
    classic_finder = None
    enhanced_finder = None
    finders_available = False


# Pydantic models
class EventQuery(BaseModel):
    """Natural language event search query."""
    text: str = Field(..., description="Natural language query")
    max_events: int = Field(10, ge=1, le=50, description="Max events to return")
    use_enhanced: bool = Field(True, description="Use HF-enhanced models")
    use_smart_extraction: bool = Field(True, description="Use QA model for extraction")
    use_semantic_ranking: bool = Field(True, description="Use semantic ranking")


class StructuredEventQuery(BaseModel):
    """Structured event search parameters."""
    topic: str = Field(..., description="Event topic")
    location: Optional[str] = Field(None, description="City or region")
    date_range: Optional[dict] = Field(None, description="Date range")
    preferences: Optional[dict] = Field(None, description="Preferences (online, free, etc.)")
    max_events: int = Field(10, ge=1, le=50)
    use_enhanced: bool = Field(True, description="Use HF models")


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
    relevance_score: Optional[float] = None
    extraction_method: Optional[str] = None


class EventResponse(BaseModel):
    """Response containing list of events."""
    query: str
    events: List[Event]
    count: int
    enhanced: bool = False


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    components: dict
    features: dict


# API Endpoints

@app.get("/", response_model=dict)
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Enhanced Event Concierge API",
        "version": "2.0.0",
        "description": "Find events using NLP + Hugging Face transformers",
        "features": {
            "classic_nlp": "spaCy-based parsing",
            "enhanced_nlp": "HF transformer models",
            "smart_extraction": "QA-based event extraction",
            "semantic_ranking": "Sentence transformers",
            "mcp_server": "Model Context Protocol support"
        },
        "endpoints": {
            "POST /events": "Find events (classic or enhanced)",
            "POST /events/enhanced": "Find events (enhanced only)",
            "POST /events/search": "Structured search",
            "GET /health": "Health check",
            "GET /docs": "Interactive API documentation"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    components = {
        "classic_finder": classic_finder is not None,
        "enhanced_finder": enhanced_finder is not None,
        "api_key_configured": bool(os.environ.get("SERP_API_KEY"))
    }
    
    features = {
        "hf_transformers": enhanced_finder is not None,
        "smart_extraction": enhanced_finder is not None,
        "semantic_ranking": enhanced_finder is not None,
        "mcp_support": True
    }
    
    status = "healthy" if all(components.values()) else "degraded"
    
    return HealthResponse(
        status=status,
        version="2.0.0",
        components=components,
        features=features
    )


@app.post("/events", response_model=EventResponse)
async def find_events(query: EventQuery):
    """
    Find events from natural language query.
    
    Supports both classic and enhanced modes.
    Enhanced mode uses HF transformers for better accuracy.
    """
    if not finders_available:
        raise HTTPException(
            status_code=503,
            detail="Service not available. Check configuration."
        )
    
    try:
        if query.use_enhanced and enhanced_finder:
            # Use enhanced finder with HF models
            events = enhanced_finder.find_events(
                query.text,
                max_events=query.max_events,
                use_smart_extraction=query.use_smart_extraction,
                use_semantic_ranking=query.use_semantic_ranking
            )
            enhanced = True
        else:
            # Use classic finder
            events = classic_finder.find_events(
                query.text,
                max_events=query.max_events
            )
            enhanced = False
        
        return EventResponse(
            query=query.text,
            events=[Event(**event) for event in events],
            count=len(events),
            enhanced=enhanced
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error finding events: {str(e)}"
        )


@app.post("/events/enhanced", response_model=EventResponse)
async def find_events_enhanced(query: EventQuery):
    """
    Find events using enhanced HF models (forced).
    
    This endpoint always uses the enhanced pipeline with:
    - HF transformer NLP
    - QA-based extraction
    - Semantic ranking
    """
    if not enhanced_finder:
        raise HTTPException(
            status_code=503,
            detail="Enhanced features not available. Install HF dependencies."
        )
    
    try:
        events = enhanced_finder.find_events(
            query.text,
            max_events=query.max_events,
            use_smart_extraction=True,
            use_semantic_ranking=True
        )
        
        return EventResponse(
            query=query.text,
            events=[Event(**event) for event in events],
            count=len(events),
            enhanced=True
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error in enhanced search: {str(e)}"
        )


@app.post("/events/search", response_model=EventResponse)
async def search_events(query: StructuredEventQuery):
    """
    Find events using structured parameters.
    """
    if not finders_available:
        raise HTTPException(
            status_code=503,
            detail="Service not available."
        )
    
    try:
        if query.use_enhanced and enhanced_finder:
            events = enhanced_finder.find_events_structured(
                topic=query.topic,
                location=query.location,
                date_range=query.date_range,
                preferences=query.preferences,
                max_events=query.max_events
            )
            enhanced = True
        else:
            events = classic_finder.search_events(
                topic=query.topic,
                location=query.location,
                max_events=query.max_events
            )
            enhanced = False
        
        # Build query string
        query_parts = [query.topic]
        if query.location:
            query_parts.append(f"in {query.location}")
        query_str = " ".join(query_parts)
        
        return EventResponse(
            query=query_str,
            events=[Event(**event) for event in events],
            count=len(events),
            enhanced=enhanced
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching events: {str(e)}"
        )


@app.get("/features")
async def list_features():
    """List available features and models."""
    return {
        "classic_features": {
            "nlp": "spaCy NER",
            "date_parsing": "dateparser",
            "extraction": "JSON-LD + heuristics",
            "ranking": "Simple ordering"
        },
        "enhanced_features": {
            "available": enhanced_finder is not None,
            "intent_classification": "BART zero-shot",
            "ner": "BERT NER",
            "qa_extraction": "DistilBERT QA",
            "semantic_ranking": "Sentence transformers",
            "query_rewriting": "Template-based (upgradeable to LLM)"
        },
        "mcp_support": {
            "available": True,
            "tools": [
                "parse_event_query",
                "rewrite_search_query",
                "search_events_web",
                "extract_event_from_url",
                "rank_events",
                "deduplicate_events",
                "find_events_complete"
            ],
            "server": "mcp_server.py",
            "client_example": "mcp_client_example.py"
        }
    }


# Run the server
if __name__ == "__main__":
    import uvicorn
    
    if not os.environ.get("SERP_API_KEY"):
        print("\n" + "="*80)
        print("WARNING: SERP_API_KEY not found!")
        print("="*80)
        print("\nThe API will start but won't be able to search for events.")
        print("Set SERP_API_KEY in your .env file.")
        print("Get a free key at: https://serpapi.com/")
        print("\n" + "="*80 + "\n")
    
    print("\n🚀 Starting Enhanced Event Concierge API...")
    print("📍 Server: http://localhost:8000")
    print("📚 Docs: http://localhost:8000/docs")
    print("🎯 Features: http://localhost:8000/features\n")
    
    uvicorn.run(
        "app_enhanced:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

