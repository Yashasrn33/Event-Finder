"""
MCP Server for Event Concierge Agent

Exposes event discovery capabilities as MCP tools that can be orchestrated
by Claude, GPT, or other MCP-compatible models.
"""

import asyncio
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Import our enhanced components
from hf_nlp_enhanced import HFEnhancedNLPParser, QueryRewriter
from search_client import SearchClient
from hf_smart_extractor import SmartEventExtractor
from hf_semantic_ranker import SemanticEventRanker
from event_scraper import EventScraper
import os
import json


class EventConciergeMCPServer:
    """MCP Server that exposes event discovery tools."""
    
    def __init__(self):
        """Initialize all components."""
        print("Initializing Event Concierge MCP Server...")
        
        # Initialize HF-powered components
        self.nlp_parser = HFEnhancedNLPParser()
        self.query_rewriter = QueryRewriter()
        self.smart_extractor = SmartEventExtractor()
        self.semantic_ranker = SemanticEventRanker()
        
        # Initialize classic components
        self.search_client = SearchClient()
        self.basic_scraper = EventScraper()
        
        print("✓ All components initialized\n")
    
    def get_tools(self) -> List[Tool]:
        """Define MCP tools."""
        return [
            Tool(
                name="parse_event_query",
                description=(
                    "Parse a natural language query about events. "
                    "Extracts intent, topic, location, date range, and preferences "
                    "using advanced NLP models. Returns structured slots."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Natural language query (e.g., 'Find AI meetups in Boston this weekend')"
                        }
                    },
                    "required": ["query"]
                }
            ),
            Tool(
                name="rewrite_search_query",
                description=(
                    "Optimize a parsed query for web search. "
                    "Expands with synonyms and makes it more search-engine friendly."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "parsed_query": {
                            "type": "object",
                            "description": "Output from parse_event_query"
                        }
                    },
                    "required": ["parsed_query"]
                }
            ),
            Tool(
                name="search_events_web",
                description=(
                    "Search the web for event pages using an optimized query. "
                    "Returns candidate URLs with titles and snippets."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "search_query": {
                            "type": "string",
                            "description": "Optimized search query string"
                        },
                        "num_results": {
                            "type": "integer",
                            "description": "Number of results to return (default: 10)",
                            "default": 10
                        }
                    },
                    "required": ["search_query"]
                }
            ),
            Tool(
                name="extract_event_from_url",
                description=(
                    "Extract structured event data from a URL. "
                    "Uses JSON-LD extraction, QA models, and heuristics. "
                    "Returns event with title, date, location, registration URL."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "URL of event page to scrape"
                        },
                        "use_smart_extraction": {
                            "type": "boolean",
                            "description": "Use QA model for extraction (default: true)",
                            "default": True
                        }
                    },
                    "required": ["url"]
                }
            ),
            Tool(
                name="rank_events",
                description=(
                    "Rank events by semantic relevance to original query. "
                    "Uses sentence transformers to compute similarity scores."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Original user query"
                        },
                        "events": {
                            "type": "array",
                            "description": "List of event objects to rank",
                            "items": {"type": "object"}
                        },
                        "top_k": {
                            "type": "integer",
                            "description": "Return only top K results",
                            "default": 10
                        }
                    },
                    "required": ["query", "events"]
                }
            ),
            Tool(
                name="deduplicate_events",
                description=(
                    "Remove duplicate events using semantic similarity. "
                    "Useful when multiple sources list the same event."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "events": {
                            "type": "array",
                            "description": "List of event objects",
                            "items": {"type": "object"}
                        },
                        "similarity_threshold": {
                            "type": "number",
                            "description": "Similarity threshold for deduplication (default: 0.85)",
                            "default": 0.85
                        }
                    },
                    "required": ["events"]
                }
            ),
            Tool(
                name="find_events_complete",
                description=(
                    "Complete end-to-end event finding pipeline. "
                    "Takes a natural language query and returns ranked, deduplicated events. "
                    "This orchestrates all other tools automatically."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Natural language query"
                        },
                        "max_events": {
                            "type": "integer",
                            "description": "Maximum events to return (default: 10)",
                            "default": 10
                        },
                        "max_urls_to_scrape": {
                            "type": "integer",
                            "description": "Maximum URLs to scrape (default: 10)",
                            "default": 10
                        }
                    },
                    "required": ["query"]
                }
            )
        ]
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> List[TextContent]:
        """Execute a tool call."""
        try:
            if tool_name == "parse_event_query":
                result = self.nlp_parser.parse_query_enhanced(arguments["query"])
                
            elif tool_name == "rewrite_search_query":
                result = self.query_rewriter.rewrite_for_search(arguments["parsed_query"])
                
            elif tool_name == "search_events_web":
                num_results = arguments.get("num_results", 10)
                result = self.search_client.search(arguments["search_query"], num_results)
                
            elif tool_name == "extract_event_from_url":
                url = arguments["url"]
                use_smart = arguments.get("use_smart_extraction", True)
                
                # Fetch HTML
                html = self.basic_scraper.fetch_html(url)
                if not html:
                    result = {"error": f"Failed to fetch {url}"}
                else:
                    if use_smart:
                        result = self.smart_extractor.extract_from_html(html, url)
                    else:
                        result = self.basic_scraper.extract_events(url, html)
                
            elif tool_name == "rank_events":
                query = arguments["query"]
                events = arguments["events"]
                top_k = arguments.get("top_k", 10)
                result = self.semantic_ranker.rank_events(query, events, top_k)
                
            elif tool_name == "deduplicate_events":
                events = arguments["events"]
                threshold = arguments.get("similarity_threshold", 0.85)
                result = self.semantic_ranker.deduplicate_events(events, threshold)
                
            elif tool_name == "find_events_complete":
                result = await self._find_events_complete(
                    arguments["query"],
                    arguments.get("max_events", 10),
                    arguments.get("max_urls_to_scrape", 10)
                )
            
            else:
                result = {"error": f"Unknown tool: {tool_name}"}
            
            # Convert result to JSON string
            result_text = json.dumps(result, indent=2, default=str)
            
            return [TextContent(type="text", text=result_text)]
            
        except Exception as e:
            error_msg = f"Error executing {tool_name}: {str(e)}"
            return [TextContent(type="text", text=json.dumps({"error": error_msg}))]
    
    async def _find_events_complete(
        self,
        query: str,
        max_events: int,
        max_urls: int
    ) -> Dict:
        """Complete event finding pipeline."""
        print(f"\n{'='*80}")
        print(f"COMPLETE EVENT FINDING PIPELINE")
        print(f"Query: {query}")
        print(f"{'='*80}\n")
        
        # Step 1: Parse query
        print("Step 1: Parsing query...")
        parsed = self.nlp_parser.parse_query_enhanced(query)
        print(f"  → Topic: {parsed['topic']}")
        print(f"  → Location: {parsed['location']}")
        print(f"  → Intent: {parsed['intent']} (conf: {parsed['intent_confidence']:.2f})")
        
        # Step 2: Rewrite for search
        print("\nStep 2: Optimizing search query...")
        search_query = self.query_rewriter.rewrite_for_search(parsed)
        print(f"  → Search query: {search_query}")
        
        # Step 3: Search web
        print(f"\nStep 3: Searching web for {max_urls} URLs...")
        search_results = self.search_client.search(search_query, max_urls)
        print(f"  → Found {len(search_results)} candidate URLs")
        
        # Step 4: Extract events
        print(f"\nStep 4: Extracting events from URLs...")
        all_events = []
        for i, result in enumerate(search_results, 1):
            print(f"\n  [{i}/{len(search_results)}] {result['url'][:60]}...")
            
            html = self.basic_scraper.fetch_html(result["url"])
            if html:
                events = self.smart_extractor.extract_from_html(html, result["url"])
                for event in events:
                    event["source_url"] = result["url"]
                    event["search_snippet"] = result.get("snippet", "")
                all_events.extend(events)
                print(f"      → Extracted {len(events)} event(s)")
        
        print(f"\n  Total extracted: {len(all_events)} events")
        
        # Step 5: Deduplicate
        print("\nStep 5: Deduplicating events...")
        unique_events = self.semantic_ranker.deduplicate_events(all_events)
        print(f"  → {len(unique_events)} unique events")
        
        # Step 6: Rank by relevance
        print("\nStep 6: Ranking by relevance...")
        ranked_events = self.semantic_ranker.rank_events(
            query,
            unique_events,
            top_k=max_events
        )
        
        print(f"\n{'='*80}")
        print(f"PIPELINE COMPLETE: Returning {len(ranked_events)} events")
        print(f"{'='*80}\n")
        
        return {
            "query": query,
            "parsed_query": parsed,
            "search_query": search_query,
            "events": ranked_events,
            "count": len(ranked_events),
            "stats": {
                "urls_searched": len(search_results),
                "events_extracted": len(all_events),
                "unique_events": len(unique_events),
                "final_count": len(ranked_events)
            }
        }


async def main():
    """Run MCP server."""
    print("\n" + "="*80)
    print("Event Concierge MCP Server")
    print("="*80 + "\n")
    
    # Create server instance
    concierge = EventConciergeMCPServer()
    
    # Create MCP server
    server = Server("event-concierge")
    
    # Register tools
    @server.list_tools()
    async def list_tools() -> List[Tool]:
        return concierge.get_tools()
    
    @server.call_tool()
    async def call_tool(name: str, arguments: Any) -> List[TextContent]:
        return await concierge.call_tool(name, arguments)
    
    # Run server
    print("Starting MCP server on stdio...")
    print("Tools available:", [tool.name for tool in concierge.get_tools()])
    print("\nServer ready. Waiting for requests...\n")
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())

