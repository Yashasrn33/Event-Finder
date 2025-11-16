"""
Simple test script - Demonstrates functionality without requiring API key.

This script tests the NLP parsing component without making actual web requests.
"""

from nlp_parser import NLPParser


def test_parser():
    """Test the NLP parser with example queries."""
    parser = NLPParser()
    
    print("\n" + "="*80)
    print("Testing NLP Parser (No API key required)")
    print("="*80)
    
    test_queries = [
        "Find AI meetups in Boston this weekend",
        "Python conferences in San Francisco in December",
        "Hackathons in NYC next month",
        "Machine learning workshops in London",
        "Tech events in Seattle this week",
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        print("─" * 80)
        
        # Parse the query
        result = parser.parse_query(query)
        
        # Display results
        print(f"  Intent: {result['intent']}")
        print(f"  Topic: '{result['topic']}'")
        print(f"  Location: {result['location']}")
        print(f"  Date Phrases: {result['date_phrases']}")
        
        if result['parsed_dates']:
            dates_str = [d.strftime("%Y-%m-%d") for d in result['parsed_dates']]
            print(f"  Parsed Dates: {dates_str}")
        
        if result['date_range']:
            start = result['date_range']['start'].strftime("%Y-%m-%d")
            end = result['date_range']['end'].strftime("%Y-%m-%d")
            print(f"  Date Range: {start} to {end}")
        
        # Show the search query that would be built
        search_query = parser.build_search_query(result)
        print(f"  🔍 Search Query: '{search_query}'")
    
    print("\n" + "="*80)
    print("✅ Parser test complete!")
    print("="*80)
    print("\nThe parser successfully extracts:")
    print("  • Topics (keywords)")
    print("  • Locations (cities, regions)")
    print("  • Dates (normalized to date ranges)")
    print("\nTo test the full system, set up SERP_API_KEY and run:")
    print("  python example.py")
    print("="*80 + "\n")


if __name__ == "__main__":
    try:
        test_parser()
    except RuntimeError as e:
        print("\n" + "="*80)
        print("❌ ERROR")
        print("="*80)
        print(f"\n{e}\n")
        print("To fix: python -m spacy download en_core_web_sm")
        print("="*80 + "\n")

