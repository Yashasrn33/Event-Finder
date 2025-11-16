# Project Index - Event Concierge 2.0

Quick navigation guide including both classic and enhanced versions.

## 📚 Start Here

If you're new to the project, read these in order:

1. **[README.md](README.md)** - Project overview and features
2. **[QUICKSTART.md](QUICKSTART.md)** - Get running in 5 minutes
3. **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete project summary

## 🚀 Quick Actions

| I want to... | Do this... |
|--------------|------------|
| **Set up the project** | Run `./setup.sh` or see [QUICKSTART.md](QUICKSTART.md) |
| **Understand how it works** | Read [ARCHITECTURE.md](ARCHITECTURE.md) |
| **See visual diagrams** | Open [DIAGRAM.txt](DIAGRAM.txt) |
| **Use the API** | Read [API.md](API.md) |
| **Run an example** | `python example.py "Find AI meetups in Boston"` |
| **Test without API key** | `python test_example.py` |
| **Start the server** | `python app.py` → http://localhost:8000/docs |

## 📁 File Organization

### Classic Components (v1.0)

| File | Lines | Purpose |
|------|-------|---------|
| **nlp_parser.py** | ~150 | Parse queries using spaCy NER |
| **search_client.py** | ~130 | Web search via SerpAPI |
| **event_scraper.py** | ~280 | Extract events (JSON-LD + heuristics) |
| **event_finder.py** | ~180 | Classic orchestrator |
| **app.py** | ~200 | Classic FastAPI service |
| **config.py** | ~80 | Configuration management |

**Classic Total:** ~1,020 lines

### Enhanced Components (v2.0) ⭐ NEW

| File | Lines | Purpose |
|------|-------|---------|
| **hf_nlp_enhanced.py** | ~150 | HF transformer NLP (BART, BERT, QA) |
| **hf_smart_extractor.py** | ~280 | QA-based event extraction |
| **hf_semantic_ranker.py** | ~220 | Semantic ranking & deduplication |
| **event_finder_enhanced.py** | ~180 | Enhanced orchestrator with HF |
| **mcp_server.py** | ~270 | MCP server with 7 tools |
| **mcp_client_example.py** | ~150 | MCP client examples |
| **app_enhanced.py** | ~250 | Enhanced FastAPI with HF models |

**Enhanced Total:** ~1,500 lines

### Usage Examples

| File | Purpose |
|------|---------|
| **example.py** | Command-line interface example |
| **test_example.py** | Test NLP parser without API key |

### Documentation

| File | Purpose | Audience | Version |
|------|---------|----------|---------|
| **README.md** | Main documentation | Everyone | Both |
| **QUICKSTART.md** | 5-minute setup | New users | Both |
| **API.md** | API reference | API users | Classic |
| **ARCHITECTURE.md** | Technical deep dive | Developers | Classic |
| **PROJECT_SUMMARY.md** | Overview | Everyone | Classic |
| **DIAGRAM.txt** | Visual architecture | Visual learners | Both |
| **INDEX.md** | This file! | Navigation | Both |
| **HF_MCP_GUIDE.md** ⭐ | HF + MCP complete guide | Developers | Enhanced |
| **UPGRADE_SUMMARY.md** ⭐ | Before/after comparison | Everyone | Enhanced |

**Total Documentation:** ~3,000 lines

### Configuration & Setup

| File | Purpose |
|------|---------|
| **requirements.txt** | Python dependencies |
| **env.example** | Environment variable template |
| **Makefile** | Convenient setup/run commands |
| **setup.sh** | Automated setup script |
| **.gitignore** | Git ignore patterns |

## 🎯 Common Tasks

### First Time Setup

```bash
# Option 1: Automated
./setup.sh

# Option 2: Manual
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cp env.example .env
# Edit .env and add SERP_API_KEY
```

### Running Examples

```bash
# Test NLP parser (no API key)
python test_example.py

# Find events (requires API key)
python example.py "Find AI meetups in Boston"

# Start API server
python app.py
```

### Using Makefile

```bash
make setup      # Install and configure
make run        # Start API server
make example    # Run example script
make test       # Validate configuration
make clean      # Clean temp files
```

## 🏗️ Architecture Overview

```
User Query
    ↓
NLP Parser (spaCy)
    ↓
Search Query Builder
    ↓
Web Search (SerpAPI)
    ↓
Event Scraper (BeautifulSoup)
    ↓
Filter & Deduplicate
    ↓
Structured Events
```

For detailed architecture, see [ARCHITECTURE.md](ARCHITECTURE.md)

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/events` | Find events (natural language) |
| POST | `/events/search` | Find events (structured) |

For complete API docs, see [API.md](API.md)

## 📦 Components Deep Dive

### 1. NLP Parser
- **File:** [nlp_parser.py](nlp_parser.py)
- **Tech:** spaCy + dateparser
- **Purpose:** Extract topic, location, dates from natural language
- **Example:** "Find AI meetups in Boston" → `{topic: "AI meetups", location: "Boston"}`

### 2. Search Client
- **File:** [search_client.py](search_client.py)
- **Tech:** SerpAPI
- **Purpose:** Search web for event pages
- **Example:** Returns 10 candidate URLs with snippets

### 3. Event Scraper
- **File:** [event_scraper.py](event_scraper.py)
- **Tech:** BeautifulSoup + lxml
- **Purpose:** Extract structured event data from HTML
- **Strategy:** JSON-LD first, heuristics as fallback

### 4. Event Finder
- **File:** [event_finder.py](event_finder.py)
- **Purpose:** Orchestrate entire pipeline
- **Methods:** `find_events()`, `search_events()`

### 5. API Service
- **File:** [app.py](app.py)
- **Tech:** FastAPI + Pydantic
- **Purpose:** REST API with validation and docs
- **Docs:** http://localhost:8000/docs

## 🧪 Testing

```bash
# Test without API key
python test_example.py

# Validate configuration
python config.py

# Test with real queries (requires API key)
python example.py "Find Python conferences in SF"

# Test API endpoints
python app.py  # Start server
curl -X POST "http://localhost:8000/events" \
  -H "Content-Type: application/json" \
  -d '{"text": "Find AI meetups"}'
```

## 🔧 Configuration

All configuration via `.env` file:

```env
# Required
SERP_API_KEY=your_key_here

# Optional (with defaults)
SEARCH_ENGINE=google
MAX_SEARCH_RESULTS=10
SCRAPER_TIMEOUT=15
MAX_EVENTS_DEFAULT=10
FILTER_PAST_EVENTS=true
API_HOST=0.0.0.0
API_PORT=8000
```

See [config.py](config.py) for all options.

## 📊 Project Statistics

- **Total Lines:** ~3,450
- **Python Code:** ~1,020 lines
- **Documentation:** ~2,400 lines
- **Core Components:** 6 modules
- **API Endpoints:** 4 endpoints
- **Documentation Files:** 7 guides
- **Example Scripts:** 2 examples

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| NLP | spaCy |
| Date Parsing | dateparser |
| Web Search | SerpAPI |
| Scraping | BeautifulSoup |
| API Framework | FastAPI |
| Validation | Pydantic |
| Server | uvicorn |

## 📖 Learning Path

### Beginner
1. Read [README.md](README.md)
2. Follow [QUICKSTART.md](QUICKSTART.md)
3. Run `test_example.py`
4. Try simple queries with `example.py`

### Intermediate
1. Read [ARCHITECTURE.md](ARCHITECTURE.md)
2. Study [nlp_parser.py](nlp_parser.py)
3. Understand [event_scraper.py](event_scraper.py)
4. Explore API with `/docs`

### Advanced
1. Read all component code
2. Modify [event_finder.py](event_finder.py)
3. Add custom scrapers
4. Implement improvements (see [ARCHITECTURE.md](ARCHITECTURE.md))

## 🔍 Troubleshooting

| Problem | Solution |
|---------|----------|
| "spaCy model not found" | `python -m spacy download en_core_web_sm` |
| "SERP_API_KEY not found" | Add key to `.env` file |
| "No events found" | Try broader topics or popular cities |
| Import errors | `pip install -r requirements.txt` |
| API not starting | Check port 8000 is available |

## 🎓 What You'll Learn

By exploring this project:

- ✅ Named Entity Recognition (NER)
- ✅ Natural language parsing with spaCy
- ✅ Web scraping with BeautifulSoup
- ✅ JSON-LD structured data extraction
- ✅ REST API design with FastAPI
- ✅ Data validation with Pydantic
- ✅ Search API integration
- ✅ Pipeline architecture
- ✅ Error handling patterns
- ✅ Documentation best practices

## 🚀 Next Steps

After understanding the basics:

1. **Extend it:**
   - Add caching (Redis)
   - Implement async scraping
   - Add custom site scrapers
   - Build a frontend

2. **Learn more:**
   - Study spaCy documentation
   - Learn about schema.org
   - Explore FastAPI features
   - Practice web scraping

3. **Build something new:**
   - Job search aggregator
   - Real estate finder
   - Recipe discovery
   - News aggregator

## 📞 Getting Help

1. Read the documentation in this order:
   - [QUICKSTART.md](QUICKSTART.md)
   - [README.md](README.md)
   - [ARCHITECTURE.md](ARCHITECTURE.md)

2. Check example scripts:
   - [example.py](example.py)
   - [test_example.py](test_example.py)

3. Review the code:
   - Start with [nlp_parser.py](nlp_parser.py)
   - Then [event_finder.py](event_finder.py)

4. Test components individually:
   - Run each `.py` file with `python filename.py`
   - Most have built-in examples

## 🎉 Success Criteria

You'll know you're successful when:

- ✅ `./setup.sh` completes without errors
- ✅ `python test_example.py` shows parsed queries
- ✅ `python example.py "Find events"` returns real events
- ✅ API at http://localhost:8000/docs works
- ✅ You understand the basic flow
- ✅ You can modify queries and get results

## 📝 Quick Reference

### Essential Commands
```bash
./setup.sh                          # One-time setup
python test_example.py              # Test NLP
python example.py "your query"      # Find events
python app.py                       # Start API
make setup && make run              # Setup + run
```

### Essential Files
- **Setup:** `setup.sh`, `requirements.txt`, `.env`
- **Code:** `event_finder.py`, `nlp_parser.py`, `event_scraper.py`
- **Docs:** `README.md`, `QUICKSTART.md`, `API.md`
- **Examples:** `example.py`, `test_example.py`

### Essential URLs
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- Get API Key: https://serpapi.com/

---

**Happy coding! 🚀**

This is a complete, working event discovery system built with pure NLP - no LLMs required!

