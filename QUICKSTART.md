# Quick Start Guide

Get your event concierge running in 5 minutes!

## 1. Install Dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Or use the Makefile:
```bash
make setup
```

## 2. Get API Key

1. Go to [SerpAPI](https://serpapi.com/)
2. Sign up for a free account
3. Get your API key from the dashboard

## 3. Configure Environment

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and add your key:
```
SERP_API_KEY=your_actual_key_here
```

## 4. Run It!

### Option A: Command Line

```bash
python example.py "Find AI meetups in Boston this weekend"
```

### Option B: API Server

Start the server:
```bash
python app.py
```

Test it:
```bash
curl -X POST "http://localhost:8000/events" \
  -H "Content-Type: application/json" \
  -d '{"text": "Find Python conferences in San Francisco"}'
```

Visit the interactive docs: http://localhost:8000/docs

### Option C: Python Code

```python
from event_finder import EventFinder

finder = EventFinder()
events = finder.find_events("Find hackathons in NYC next month")

for event in events:
    print(f"{event['title']}")
    print(f"  📅 {event['start_date']}")
    print(f"  🔗 {event['register_url']}\n")
```

## Example Queries

Try these queries:

- "Find AI meetups in Boston this weekend"
- "Python conferences in San Francisco in December"
- "Hackathons in NYC next month"
- "Machine learning workshops in London"
- "Tech events in Seattle this week"
- "Blockchain conferences in Miami"

## Troubleshooting

### "spaCy model not found"
Run: `python -m spacy download en_core_web_sm`

### "SERP_API_KEY not found"
Make sure your `.env` file exists and contains the key.

### "No events found"
Try:
- More general topics ("tech events" instead of "quantum computing meetups")
- Popular cities (Boston, SF, NYC, Seattle, London)
- Broader time ranges ("this month" instead of "today")

## What's Next?

Check out the full [README.md](README.md) for:
- Architecture details
- Component documentation
- Improvement ideas
- Advanced configuration

Happy event hunting! 🎉

