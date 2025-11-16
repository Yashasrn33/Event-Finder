"""
Enhanced NLP Parser with Hugging Face Models

Uses transformer models for:
- Intent classification
- Named Entity Recognition
- Slot filling
- Query rewriting
"""

import warnings
warnings.filterwarnings('ignore')

from typing import Dict, List, Optional, Tuple
from transformers import (
    pipeline,
    AutoTokenizer,
    AutoModelForTokenClassification,
    AutoModelForQuestionAnswering,
    AutoModelForCausalLM
)
import torch
from dateparser import parse as parse_date
from datetime import datetime, timedelta


class HFEnhancedNLPParser:
    """Enhanced NLP parser using Hugging Face transformer models."""
    
    def __init__(
        self,
        use_gpu: bool = torch.cuda.is_available(),
        intent_model: str = "facebook/bart-large-mnli",  # Zero-shot classification
        ner_model: str = "dslim/bert-base-NER",
        qa_model: str = "distilbert-base-cased-distilled-squad"
    ):
        """
        Initialize HF models for enhanced NLP.
        
        Args:
            use_gpu: Whether to use GPU if available
            intent_model: Model for intent classification
            ner_model: Model for named entity recognition
            qa_model: Model for question answering
        """
        self.device = 0 if use_gpu and torch.cuda.is_available() else -1
        
        print("Loading HF models (this may take a moment on first run)...")
        
        # Intent classifier (zero-shot)
        self.intent_classifier = pipeline(
            "zero-shot-classification",
            model=intent_model,
            device=self.device
        )
        
        # NER pipeline for entity extraction
        self.ner_pipeline = pipeline(
            "ner",
            model=ner_model,
            aggregation_strategy="simple",
            device=self.device
        )
        
        # QA model for extracting specific slots
        self.qa_pipeline = pipeline(
            "question-answering",
            model=qa_model,
            device=self.device
        )
        
        print("✓ HF models loaded successfully")
    
    def classify_intent(self, text: str) -> Tuple[str, float]:
        """
        Classify user intent using zero-shot classification.
        
        Args:
            text: User query
        
        Returns:
            (intent_label, confidence_score)
        """
        candidate_labels = [
            "find events",
            "search for events",
            "get event details",
            "compare events",
            "summarize events",
            "recommend events"
        ]
        
        result = self.intent_classifier(text, candidate_labels)
        
        # Map to standardized intent
        intent_map = {
            "find events": "find_events",
            "search for events": "find_events",
            "get event details": "get_details",
            "compare events": "compare",
            "summarize events": "summarize",
            "recommend events": "recommend"
        }
        
        top_label = result["labels"][0]
        intent = intent_map.get(top_label, "find_events")
        score = result["scores"][0]
        
        return intent, score
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract named entities using transformer NER.
        
        Args:
            text: User query
        
        Returns:
            Dict with entity types and values
        """
        entities = self.ner_pipeline(text)
        
        # Group by entity type
        grouped = {
            "locations": [],
            "organizations": [],
            "persons": [],
            "dates": [],
            "misc": []
        }
        
        for ent in entities:
            entity_type = ent["entity_group"]
            word = ent["word"]
            
            if entity_type in ("LOC", "GPE"):
                grouped["locations"].append(word)
            elif entity_type == "ORG":
                grouped["organizations"].append(word)
            elif entity_type == "PER":
                grouped["persons"].append(word)
            elif entity_type == "DATE":
                grouped["dates"].append(word)
            else:
                grouped["misc"].append(word)
        
        return grouped
    
    def extract_slot_with_qa(self, text: str, question: str) -> Optional[str]:
        """
        Extract a specific slot using QA approach.
        
        Args:
            text: User query
            question: Question to ask about the text
        
        Returns:
            Extracted answer or None
        """
        try:
            result = self.qa_pipeline(question=question, context=text)
            if result["score"] > 0.1:  # Low confidence threshold
                return result["answer"]
        except Exception:
            pass
        return None
    
    def parse_query_enhanced(self, text: str) -> Dict:
        """
        Parse query using all HF models for robust extraction.
        
        Args:
            text: User query
        
        Returns:
            Dict with intent, slots, entities, and metadata
        """
        # Classify intent
        intent, intent_confidence = self.classify_intent(text)
        
        # Extract entities
        entities = self.extract_entities(text)
        
        # Extract specific slots using QA
        topic = self.extract_slot_with_qa(
            text,
            "What type of events is the user looking for?"
        )
        
        location = self.extract_slot_with_qa(
            text,
            "What city or location is mentioned?"
        )
        
        # Use NER locations as fallback
        if not location and entities["locations"]:
            location = entities["locations"][0]
        
        # Extract date info
        date_str = self.extract_slot_with_qa(
            text,
            "When does the user want to attend events?"
        )
        
        # Parse dates
        parsed_dates = []
        date_phrases = entities["dates"] if entities["dates"] else []
        
        # Add QA-extracted date
        if date_str:
            date_phrases.append(date_str)
        
        for phrase in date_phrases:
            parsed = parse_date(
                phrase,
                settings={'PREFER_DATES_FROM': 'future'}
            )
            if parsed:
                parsed_dates.append(parsed)
        
        # Compute date range
        date_range = None
        if parsed_dates:
            if len(parsed_dates) == 1:
                start = parsed_dates[0]
                end = start + timedelta(days=7)
            else:
                start = min(parsed_dates)
                end = max(parsed_dates)
            
            date_range = {
                "start": start.isoformat(),
                "end": end.isoformat()
            }
        
        # Extract topic from entities if QA didn't find it
        if not topic:
            # Use organizations or misc entities as topic hints
            topic_hints = entities["organizations"] + entities["misc"]
            if topic_hints:
                topic = " ".join(topic_hints[:3])
            else:
                # Extract keywords (simple approach)
                words = text.lower().split()
                stop_words = {"find", "search", "looking", "for", "in", "at", "the", "a", "an"}
                keywords = [w for w in words if w not in stop_words]
                topic = " ".join(keywords[:3]) if keywords else "events"
        
        # Extract preferences
        preferences = self._extract_preferences(text)
        
        return {
            "intent": intent,
            "intent_confidence": intent_confidence,
            "topic": topic or "events",
            "location": location,
            "date_phrases": date_phrases,
            "parsed_dates": [d.isoformat() for d in parsed_dates],
            "date_range": date_range,
            "entities": entities,
            "preferences": preferences,
            "original_query": text
        }
    
    def _extract_preferences(self, text: str) -> Dict:
        """Extract user preferences (online/offline, price, etc.)"""
        text_lower = text.lower()
        
        preferences = {
            "online": None,
            "free": None,
            "keywords": []
        }
        
        # Check for online/offline
        if "online" in text_lower or "virtual" in text_lower or "remote" in text_lower:
            preferences["online"] = True
        elif "in-person" in text_lower or "physical" in text_lower or "offline" in text_lower:
            preferences["online"] = False
        
        # Check for price preferences
        if "free" in text_lower or "no cost" in text_lower:
            preferences["free"] = True
        elif "paid" in text_lower or "ticket" in text_lower:
            preferences["free"] = False
        
        # Extract quality keywords
        quality_keywords = ["cheap", "expensive", "premium", "exclusive", "popular", "trending"]
        preferences["keywords"] = [kw for kw in quality_keywords if kw in text_lower]
        
        return preferences


class QueryRewriter:
    """Rewrite user queries for better search results."""
    
    def __init__(
        self,
        model_name: str = "facebook/bart-large",
        use_gpu: bool = torch.cuda.is_available()
    ):
        """
        Initialize query rewriter.
        
        Note: For production, you might want to use a smaller model or
        a specialized paraphrase model.
        """
        self.device = 0 if use_gpu and torch.cuda.is_available() else -1
        
        # For demo, we'll use a simpler approach
        # In production, load a full causal LM like Mistral or LLaMA
        print("Query rewriter initialized (using template-based approach)")
        self.use_model = False  # Set to True to use actual LLM
    
    def rewrite_for_search(self, parsed_query: Dict) -> str:
        """
        Rewrite parsed query into search-optimized string.
        
        Args:
            parsed_query: Output from parse_query_enhanced
        
        Returns:
            Optimized search query string
        """
        parts = []
        
        # Add topic with synonyms
        topic = parsed_query.get("topic", "")
        if topic:
            parts.append(topic)
            
            # Add common synonyms
            if "ai" in topic.lower():
                parts.append("machine learning artificial intelligence")
            elif "ml" in topic.lower():
                parts.append("machine learning")
            elif "web3" in topic.lower():
                parts.append("blockchain crypto")
        
        # Add "events" or "meetups"
        if "event" not in " ".join(parts).lower():
            parts.append("events meetups")
        
        # Add location
        location = parsed_query.get("location")
        if location:
            parts.append(location)
        
        # Add date context
        if parsed_query.get("date_phrases"):
            parts.append(parsed_query["date_phrases"][0])
        
        # Add preferences
        prefs = parsed_query.get("preferences", {})
        if prefs.get("online"):
            parts.append("online virtual")
        elif prefs.get("online") == False:
            parts.append("in-person")
        
        if prefs.get("free"):
            parts.append("free")
        
        return " ".join(parts)


# Example usage
if __name__ == "__main__":
    print("\n" + "="*80)
    print("HF Enhanced NLP Parser Demo")
    print("="*80 + "\n")
    
    # Initialize parser
    parser = HFEnhancedNLPParser()
    rewriter = QueryRewriter()
    
    # Test queries
    queries = [
        "Find AI meetups in Boston this weekend",
        "Looking for cheap online cybersec events I can attend from Boston next month",
        "Python conferences in San Francisco in December",
        "Free machine learning workshops in London"
    ]
    
    for query in queries:
        print(f"\nQuery: {query}")
        print("-" * 80)
        
        # Parse with HF models
        result = parser.parse_query_enhanced(query)
        
        print(f"Intent: {result['intent']} (confidence: {result['intent_confidence']:.2f})")
        print(f"Topic: {result['topic']}")
        print(f"Location: {result['location']}")
        print(f"Date Range: {result['date_range']}")
        print(f"Preferences: {result['preferences']}")
        
        # Rewrite for search
        search_query = rewriter.rewrite_for_search(result)
        print(f"\nOptimized Search Query: {search_query}")
        print("=" * 80)

