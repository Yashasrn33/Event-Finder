"""
Example Usage Script - Demonstrates how to use the Event Finder.

Run this script to test the event finder with sample queries.
"""

import os
import sys
from dotenv import load_dotenv
from event_finder import EventFinder


def print_event(event: dict, index: int):
    """Pretty print an event."""
    print(f"\n{'─' * 80}")
    print(f"Event #{index}")
    print(f"{'─' * 80}")
    print(f"📌 Title: {event['title']}")
    
    if event.get('start_date'):
        print(f"📅 Start: {event['start_date']}")
    
    if event.get('end_date'):
        print(f"📅 End: {event['end_date']}")
    
    if event.get('location'):
        print(f"📍 Location: {event['location']}")
    
    if event.get('organizer'):
        print(f"👥 Organizer: {event['organizer']}")
    
    if event.get('description'):
        desc = event['description']
        if len(desc) > 150:
            desc = desc[:150] + "..."
        print(f"📝 Description: {desc}")
    
    if event.get('register_url'):
        print(f"🔗 Register: {event['register_url']}")


def main():
    """Main example script."""
    # Load environment variables
    load_dotenv()
    
    # Check for API key
    if not os.environ.get("SERP_API_KEY"):
        print("\n" + "="*80)
        print("❌ ERROR: SERP_API_KEY not found!")
        print("="*80)
        print("\nPlease set your SerpAPI key:")
        print("  1. Create a .env file in this directory")
        print("  2. Add: SERP_API_KEY=your_key_here")
        print("  3. Get a free key at: https://serpapi.com/")
        print("\nOr export it in your shell:")
        print("  export SERP_API_KEY='your_key_here'")
        print("="*80 + "\n")
        sys.exit(1)
    
    # Get query from command line or use default
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = "Find AI meetups in Boston this weekend"
    
    print("\n" + "="*80)
    print("🔍 EVENT CONCIERGE - EXAMPLE USAGE")
    print("="*80)
    print(f"\n📝 Query: {query}")
    print(f"⏳ Processing...\n")
    
    try:
        # Create event finder
        finder = EventFinder()
        
        # Find events
        events = finder.find_events(query, max_events=10)
        
        # Display results
        print("\n" + "="*80)
        print(f"✅ RESULTS: Found {len(events)} event(s)")
        print("="*80)
        
        if not events:
            print("\n❌ No events found. Try:")
            print("  • A different location")
            print("  • A broader topic")
            print("  • A different time frame")
        else:
            for i, event in enumerate(events, 1):
                print_event(event, i)
        
        print("\n" + "="*80)
        print("✨ Done!")
        print("="*80 + "\n")
    
    except KeyboardInterrupt:
        print("\n\n⏸️  Interrupted by user")
        sys.exit(0)
    
    except Exception as e:
        print("\n" + "="*80)
        print(f"❌ ERROR: {e}")
        print("="*80)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

