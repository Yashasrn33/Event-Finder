## Hugging Face + MCP Enhanced Event Concierge

### Complete Guide to the Advanced Version

---

## 🎯 What's New

The enhanced version adds **Hugging Face transformer models** and **MCP (Model Context Protocol)** support to create a more intelligent, robust event discovery system.

### Key Upgrades

| Feature | Classic | Enhanced (HF + MCP) |
|---------|---------|---------------------|
| Intent Classification | Rule-based | Zero-shot BART model |
| NER | spaCy | BERT transformer |
| Event Extraction | JSON-LD + heuristics | + QA model (DistilBERT) |
| Ranking | Sequential | Semantic (sentence transformers) |
| Deduplication | Exact title match | Semantic similarity |
| Orchestration | Fixed pipeline | MCP tool-based |

---

## 📦 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    USER QUERY                                │
│        "Find cheap online AI events in Boston"              │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│          HF ENHANCED NLP PARSER                              │
│  • Intent: Zero-shot classification (BART)                  │
│  • Entities: Transformer NER (BERT)                         │
│  • Slots: QA-based extraction (DistilBERT)                 │
│  • Preferences: Online/free detection                       │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│          QUERY REWRITER                                      │
│  • Expand with synonyms                                     │
│  • Optimize for search engines                              │
│  • (Upgradeable to local LLM like Mistral/LLaMA)          │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│          SEARCH CLIENT (SerpAPI)                            │
│  • Search with optimized query                              │
│  • Return candidate URLs                                    │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│          SMART EVENT EXTRACTOR                              │
│  1. Try JSON-LD (most reliable)                            │
│  2. Try QA model extraction ⭐ NEW                          │
│     • Ask: "What is the event name?"                       │
│     • Ask: "When does it take place?"                      │
│     • Ask: "Where is it located?"                          │
│  3. Fall back to heuristics                                │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│          SEMANTIC RANKER                                     │
│  • Deduplicate with embeddings ⭐ NEW                       │
│  • Rank by semantic similarity ⭐ NEW                       │
│  • Uses sentence-transformers                               │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│          RANKED EVENTS                                       │
│  Intelligent, deduplicated, relevant results                │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### 1. Install Enhanced Dependencies

```bash
pip install -r requirements.txt
```

This now includes:
- `transformers` - Hugging Face transformers
- `torch` - PyTorch for models
- `sentence-transformers` - Semantic similarity
- `mcp` - Model Context Protocol
- `accelerate` - Speed up inference

### 2. Download Models

Models download automatically on first use, but you can pre-download:

```python
# This happens automatically
from transformers import pipeline
pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
pipeline("ner", model="dslim/bert-base-NER")
pipeline("question-answering", model="distilbert-base-cased-distilled-squad")
```

### 3. Run Enhanced Version

#### Option A: Enhanced CLI

```bash
python event_finder_enhanced.py
```

#### Option B: Enhanced API

```bash
python app_enhanced.py
```

Then visit: http://localhost:8000/docs

#### Option C: MCP Server

```bash
python mcp_server.py
```

---

## 🛠️ Components Deep Dive

### 1. HF Enhanced NLP Parser (`hf_nlp_enhanced.py`)

**What it does:** Parses queries using transformer models instead of just spaCy.

**Key Features:**

**Intent Classification (Zero-shot)**
```python
from hf_nlp_enhanced import HFEnhancedNLPParser

parser = HFEnhancedNLPParser()
result = parser.parse_query_enhanced("Find cheap online AI events in Boston")

# Returns:
{
  "intent": "find_events",
  "intent_confidence": 0.95,
  "topic": "AI events",
  "location": "Boston",
  "preferences": {
    "online": True,
    "free": True
  },
  "date_range": {...}
}
```

**How it works:**
- Uses BART zero-shot classification for intent
- BERT NER for entity extraction
- QA model for slot filling
- Handles complex queries better than rules

**Models Used:**
- Intent: `facebook/bart-large-mnli`
- NER: `dslim/bert-base-NER`
- QA: `distilbert-base-cased-distilled-squad`

---

### 2. Smart Event Extractor (`hf_smart_extractor.py`)

**What it does:** Extracts events from messy HTML using QA models.

**Strategy:**
1. Try JSON-LD (still the best when available)
2. Use QA model to ask questions about the page
3. Fall back to heuristics

**Example:**

```python
from hf_smart_extractor import SmartEventExtractor

extractor = SmartEventExtractor()
events = extractor.extract_from_html(html, url)

# The QA model asks:
# - "What is the name of the event?"
# - "When does the event take place?"
# - "Where does the event take place?"
# - "Who is organizing this event?"
```

**Why this works:**
- QA models can find answers in unstructured text
- More robust than regex/heuristics
- Works even when HTML structure varies
- No need for site-specific scrapers

**Model Used:**
- `distilbert-base-cased-distilled-squad`

---

### 3. Semantic Ranker (`hf_semantic_ranker.py`)

**What it does:** Ranks and deduplicates using semantic similarity.

**Features:**

**Semantic Ranking**
```python
from hf_semantic_ranker import SemanticEventRanker

ranker = SemanticEventRanker()
ranked = ranker.rank_events(
    "Find AI meetups in Boston",
    events,
    top_k=10
)

# Each event gets a relevance_score based on semantic similarity
```

**Semantic Deduplication**
```python
unique = ranker.deduplicate_events(events, similarity_threshold=0.85)
# Removes events that are >85% similar (same event, different sites)
```

**Why this works:**
- Embeddings capture meaning, not just keywords
- "AI meetup" and "machine learning discussion" are recognized as similar
- Deduplication works even when titles differ slightly
- Much better than exact string matching

**Model Used:**
- `all-MiniLM-L6-v2` (fast, good quality)

---

### 4. MCP Server (`mcp_server.py`)

**What it does:** Exposes all capabilities as MCP tools for orchestration.

**Available Tools:**

| Tool | Description |
|------|-------------|
| `parse_event_query` | Parse natural language with HF models |
| `rewrite_search_query` | Optimize query for search |
| `search_events_web` | Search with SerpAPI |
| `extract_event_from_url` | Extract event from URL (smart or basic) |
| `rank_events` | Rank by semantic relevance |
| `deduplicate_events` | Remove duplicates semantically |
| `find_events_complete` | Full pipeline (orchestrates all tools) |

**Why MCP?**

1. **Standardized Interface:** Tools have JSON schemas, descriptions
2. **Model Orchestration:** Claude/GPT can decide which tools to call
3. **Composable:** Mix and match tools for different workflows
4. **Testable:** Each tool can be tested independently

**Example: MCP Client**

```python
# See mcp_client_example.py
async with ClientSession(read, write) as session:
    # Call a tool
    result = await session.call_tool(
        "find_events_complete",
        arguments={"query": "Find AI meetups in Boston", "max_events": 5}
    )
    
    events = json.loads(result.content[0].text)
```

---

## 🎨 Usage Examples

### Example 1: Enhanced Python API

```python
from event_finder_enhanced import EnhancedEventFinder

# Initialize with HF models
finder = EnhancedEventFinder(use_gpu=False)  # Set to True if you have GPU

# Find events
events = finder.find_events(
    "Find cheap online cybersecurity events next month",
    max_events=10,
    use_smart_extraction=True,  # Use QA model
    use_semantic_ranking=True    # Use embeddings
)

for event in events:
    print(f"{event['title']} (relevance: {event['relevance_score']:.3f})")
```

### Example 2: Enhanced REST API

```bash
# Start server
python app_enhanced.py

# Use enhanced endpoint
curl -X POST "http://localhost:8000/events/enhanced" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Find AI meetups in Boston",
    "max_events": 5,
    "use_enhanced": true,
    "use_smart_extraction": true,
    "use_semantic_ranking": true
  }'
```

### Example 3: MCP Tools

```bash
# Start MCP server
python mcp_server.py

# Use MCP client
python mcp_client_example.py

# Or interactive mode
python mcp_client_example.py --interactive
```

### Example 4: Individual Components

```python
# Just use the NLP parser
from hf_nlp_enhanced import HFEnhancedNLPParser

parser = HFEnhancedNLPParser()
result = parser.parse_query_enhanced("Find AI meetups in Boston")
print(result['intent'], result['topic'], result['location'])

# Just use semantic ranking
from hf_semantic_ranker import SemanticEventRanker

ranker = SemanticEventRanker()
ranked = ranker.rank_events("AI meetups", events)
```

---

## ⚙️ Configuration

### Environment Variables

Add to `.env`:

```env
# Existing
SERP_API_KEY=your_key_here
SEARCH_ENGINE=google

# New options
USE_GPU=false                    # Set to true if you have CUDA
HF_HOME=/path/to/models          # Optional: custom model cache location
```

### Model Selection

Edit the component files to use different models:

```python
# In hf_nlp_enhanced.py
parser = HFEnhancedNLPParser(
    intent_model="facebook/bart-large-mnli",  # Change this
    ner_model="dslim/bert-base-NER",          # Or this
    qa_model="distilbert-base-cased-distilled-squad"  # Or this
)
```

**Recommended alternatives:**
- Intent: `typeform/distilbert-base-uncased-mnli` (faster)
- NER: `Jean-Baptiste/roberta-large-ner-english` (more accurate)
- QA: `deepset/roberta-base-squad2` (better accuracy)
- Embeddings: `all-mpnet-base-v2` (more accurate, slower)

---

## 🚄 Performance

### Model Sizes & Speed

| Component | Model | Size | First Load | Inference |
|-----------|-------|------|------------|-----------|
| Intent | BART-large | ~1.6GB | ~30s | ~200ms |
| NER | BERT-base | ~440MB | ~10s | ~100ms |
| QA | DistilBERT | ~260MB | ~5s | ~150ms |
| Embeddings | MiniLM | ~90MB | ~3s | ~50ms |

### GPU vs CPU

| Operation | CPU | GPU (RTX 3070) |
|-----------|-----|----------------|
| Parse query | ~300ms | ~50ms |
| Extract event (QA) | ~500ms | ~80ms |
| Rank 20 events | ~200ms | ~30ms |

### Optimization Tips

1. **Use GPU if available:**
```python
finder = EnhancedEventFinder(use_gpu=True)
```

2. **Pre-load models:**
Models cache after first use, so first run is slower.

3. **Use smaller models:**
```python
# Faster alternatives
intent_model="typeform/distilbert-base-uncased-mnli"  # 260MB vs 1.6GB
```

4. **Batch processing:**
```python
# Rank multiple queries at once
ranker.rank_events(query, all_events, top_k=50)
```

---

## 🆚 Comparison: Classic vs Enhanced

### Query: "Find cheap online AI events in Boston next month"

#### Classic Pipeline
```
Input → spaCy NER
  ↓
location: "Boston" (found)
topic: "AI events" (found)
preferences: {} (NOT detected - "cheap" and "online" missed)
  ↓
Search: "AI events events Boston next month"
  ↓
Scrape → JSON-LD or heuristics only
  ↓
Simple dedup (exact title match)
  ↓
Sequential ordering
```

**Result:** Misses "cheap" and "online" preferences, less accurate extraction

#### Enhanced Pipeline
```
Input → HF Zero-shot + BERT NER + QA
  ↓
intent: "find_events" (0.95 confidence)
location: "Boston" (found)
topic: "AI events" (found)
preferences: {online: true, free: true} ✓ DETECTED
  ↓
Query rewriter: "AI machine learning events online virtual free Boston next month"
  ↓
Search: Better query → better results
  ↓
Scrape → JSON-LD + QA model extraction ✓ MORE ACCURATE
  ↓
Semantic dedup (similarity-based) ✓ CATCHES MORE DUPLICATES
  ↓
Semantic ranking ✓ RELEVANCE SCORES
```

**Result:** Understands preferences, better extraction, smarter ranking

---

## 🔧 Extending the System

### Add a Local LLM for Query Rewriting

Replace template-based rewriting with Mistral/LLaMA:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

class LLMQueryRewriter:
    def __init__(self):
        model_name = "mistralai/Mistral-7B-Instruct-v0.2"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            device_map="auto",
            load_in_8bit=True  # Quantization for efficiency
        )
    
    def rewrite(self, query):
        prompt = f"Rewrite as a web search query: {query}\n\nQuery:"
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
        outputs = self.model.generate(**inputs, max_new_tokens=32)
        return self.tokenizer.decode(outputs[0], skip_special_tokens=True)
```

### Add Custom MCP Tools

```python
# In mcp_server.py

Tool(
    name="save_to_calendar",
    description="Save an event to user's calendar",
    inputSchema={
        "type": "object",
        "properties": {
            "event": {"type": "object"},
            "calendar_id": {"type": "string"}
        }
    }
)

async def save_to_calendar(event, calendar_id):
    # Your implementation
    pass
```

### Fine-tune Models

Fine-tune NER for event-specific entities:

```python
from transformers import AutoModelForTokenClassification, Trainer

# Define your custom labels
labels = ["O", "B-EVENT", "I-EVENT", "B-VENUE", "I-VENUE", "B-DATE", "I-DATE"]

# Load base model
model = AutoModelForTokenClassification.from_pretrained(
    "dslim/bert-base-NER",
    num_labels=len(labels)
)

# Train on your labeled data
trainer = Trainer(model=model, train_dataset=your_dataset)
trainer.train()
```

---

## 📚 Files Reference

| File | Purpose |
|------|---------|
| `hf_nlp_enhanced.py` | HF-powered NLP parser |
| `hf_smart_extractor.py` | QA-based event extraction |
| `hf_semantic_ranker.py` | Semantic ranking & dedup |
| `event_finder_enhanced.py` | Enhanced orchestrator |
| `mcp_server.py` | MCP server implementation |
| `mcp_client_example.py` | MCP client examples |
| `app_enhanced.py` | Enhanced FastAPI app |
| `requirements.txt` | Updated with HF dependencies |

---

## 🎓 Learning Resources

- **Hugging Face Course:** https://huggingface.co/course
- **Sentence Transformers:** https://www.sbert.net/
- **MCP Specification:** https://modelcontextprotocol.io/
- **spaCy → Transformers Migration:** https://spacy.io/usage/embeddings-transformers

---

## 🐛 Troubleshooting

### Models won't download

```bash
# Set HF cache location
export HF_HOME=/path/with/space

# Or download manually
from transformers import pipeline
pipeline("ner", model="dslim/bert-base-NER")
```

### Out of memory

```python
# Use smaller models or quantization
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "mistralai/Mistral-7B-Instruct-v0.2",
    load_in_8bit=True,  # Quantization
    device_map="auto"
)
```

### Slow inference

```python
# Use GPU
finder = EnhancedEventFinder(use_gpu=True)

# Or use smaller/faster models
parser = HFEnhancedNLPParser(
    intent_model="typeform/distilbert-base-uncased-mnli",  # Faster
    ner_model="dslim/bert-base-NER"
)
```

---

## 🎯 Next Steps

1. **Try the enhanced version:** `python event_finder_enhanced.py`
2. **Explore MCP tools:** `python mcp_client_example.py`
3. **Experiment with models:** Try different HF models
4. **Add your own tools:** Extend the MCP server
5. **Fine-tune:** Train models on your own event data

---

**The enhanced system is now a powerful, modular event discovery platform powered by state-of-the-art NLP models!** 🚀

