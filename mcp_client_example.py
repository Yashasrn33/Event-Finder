"""
MCP Client Example

Demonstrates how to use the Event Concierge MCP Server from a client application.
"""

import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def run_mcp_example():
    """Example of using MCP tools."""
    
    print("\n" + "="*80)
    print("Event Concierge MCP Client Example")
    print("="*80 + "\n")
    
    # Server parameters (points to our MCP server)
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"],
        env=None
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize
            await session.initialize()
            
            # List available tools
            tools_result = await session.list_tools()
            print("Available tools:")
            for tool in tools_result.tools:
                print(f"  • {tool.name}: {tool.description[:60]}...")
            print()
            
            # Example 1: Parse a query
            print("\n" + "-"*80)
            print("Example 1: Parse Event Query")
            print("-"*80 + "\n")
            
            query = "Find AI meetups in Boston this weekend"
            print(f"Query: {query}\n")
            
            parse_result = await session.call_tool(
                "parse_event_query",
                arguments={"query": query}
            )
            
            parsed = json.loads(parse_result.content[0].text)
            print("Parsed result:")
            print(f"  Intent: {parsed['intent']}")
            print(f"  Topic: {parsed['topic']}")
            print(f"  Location: {parsed['location']}")
            print(f"  Preferences: {parsed['preferences']}")
            
            # Example 2: Rewrite for search
            print("\n" + "-"*80)
            print("Example 2: Rewrite Search Query")
            print("-"*80 + "\n")
            
            rewrite_result = await session.call_tool(
                "rewrite_search_query",
                arguments={"parsed_query": parsed}
            )
            
            search_query = json.loads(rewrite_result.content[0].text)
            print(f"Optimized search query: {search_query}")
            
            # Example 3: Complete pipeline
            print("\n" + "-"*80)
            print("Example 3: Complete Event Finding Pipeline")
            print("-"*80 + "\n")
            
            complete_result = await session.call_tool(
                "find_events_complete",
                arguments={
                    "query": query,
                    "max_events": 5,
                    "max_urls_to_scrape": 3
                }
            )
            
            result = json.loads(complete_result.content[0].text)
            
            print(f"\nFound {result['count']} events:")
            print(f"Stats: {result['stats']}\n")
            
            for i, event in enumerate(result['events'][:3], 1):
                print(f"{i}. {event['title']}")
                if event.get('start_date'):
                    print(f"   Date: {event['start_date']}")
                if event.get('location'):
                    print(f"   Location: {event['location']}")
                if event.get('relevance_score'):
                    print(f"   Relevance: {event['relevance_score']:.3f}")
                print(f"   URL: {event['register_url']}")
                print()
    
    print("="*80)
    print("MCP Client Example Complete")
    print("="*80 + "\n")


async def interactive_mcp_client():
    """Interactive MCP client for testing."""
    
    print("\n" + "="*80)
    print("Interactive Event Concierge MCP Client")
    print("="*80 + "\n")
    print("Type queries or 'quit' to exit\n")
    
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"],
        env=None
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            while True:
                try:
                    query = input("\nQuery: ").strip()
                    
                    if query.lower() in ("quit", "exit", "q"):
                        break
                    
                    if not query:
                        continue
                    
                    print("\nSearching...")
                    
                    result = await session.call_tool(
                        "find_events_complete",
                        arguments={
                            "query": query,
                            "max_events": 5,
                            "max_urls_to_scrape": 5
                        }
                    )
                    
                    data = json.loads(result.content[0].text)
                    
                    print(f"\n✓ Found {data['count']} events:\n")
                    
                    for i, event in enumerate(data['events'], 1):
                        print(f"{i}. {event['title']}")
                        if event.get('start_date'):
                            print(f"   📅 {event['start_date']}")
                        if event.get('location'):
                            print(f"   📍 {event['location']}")
                        print(f"   🔗 {event['register_url'][:60]}...")
                        print()
                
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    print(f"\nError: {e}")
    
    print("\nGoodbye!")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        asyncio.run(interactive_mcp_client())
    else:
        asyncio.run(run_mcp_example())

