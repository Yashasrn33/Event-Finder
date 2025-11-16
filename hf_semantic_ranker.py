"""
Semantic Event Ranker using Sentence Transformers

Ranks and deduplicates events using semantic similarity.
"""

import warnings
warnings.filterwarnings('ignore')

from typing import List, Dict, Tuple, Optional
from sentence_transformers import SentenceTransformer, util
import torch
import numpy as np


class SemanticEventRanker:
    """Rank and deduplicate events using semantic embeddings."""
    
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        use_gpu: bool = torch.cuda.is_available()
    ):
        """
        Initialize sentence transformer model.
        
        Args:
            model_name: Name of sentence-transformers model
            use_gpu: Whether to use GPU
        """
        self.device = "cuda" if use_gpu and torch.cuda.is_available() else "cpu"
        
        print(f"Loading semantic model: {model_name}...")
        self.model = SentenceTransformer(model_name, device=self.device)
        print(f"✓ Model loaded on {self.device}")
    
    def rank_events(
        self,
        query: str,
        events: List[Dict],
        top_k: Optional[int] = None
    ) -> List[Dict]:
        """
        Rank events by semantic similarity to query.
        
        Args:
            query: Original user query
            events: List of event dictionaries
            top_k: Return only top K results
        
        Returns:
            Events sorted by relevance (highest first)
        """
        if not events:
            return []
        
        print(f"  → Ranking {len(events)} events by relevance...")
        
         # Create text representations of events
        event_texts = []
        for event in events:
            parts = []
            if event.get("title"):
                parts.append(str(event["title"]))
            if event.get("description"):
                desc = event["description"]
                if isinstance(desc, str):
                    parts.append(desc[:200])  # Truncate long descriptions
                else:
                    parts.append(str(desc)[:200])
            if event.get("location"):
                location = event["location"]
                # Handle both string and dict locations
                if isinstance(location, dict):
                    location_str = location.get("name") or location.get("address") or str(location)
                    if location_str:
                        parts.append(str(location_str))
                else:
                    parts.append(str(location))
            if event.get("organizer"):
                organizer = event["organizer"]
                # Handle both string and dict organizers
                if isinstance(organizer, dict):
                    organizer_str = organizer.get("name") or str(organizer)
                    if organizer_str:
                        parts.append(str(organizer_str))
                else:
                    parts.append(str(organizer))
            
            event_texts.append(" ".join(parts))
        
        # Encode query and events
        query_embedding = self.model.encode(query, convert_to_tensor=True)
        event_embeddings = self.model.encode(event_texts, convert_to_tensor=True)
        
        # Compute cosine similarities
        similarities = util.cos_sim(query_embedding, event_embeddings)[0]
        
        # Sort by similarity
        ranked_indices = torch.argsort(similarities, descending=True).cpu().numpy()
        
        # Add similarity scores to events
        ranked_events = []
        for idx in ranked_indices:
            event = events[idx].copy()
            event["relevance_score"] = float(similarities[idx])
            ranked_events.append(event)
        
        # Return top K if specified
        if top_k:
            ranked_events = ranked_events[:top_k]
        
        print(f"  ✓ Ranked events (top score: {ranked_events[0]['relevance_score']:.3f})")
        
        return ranked_events
    
    def deduplicate_events(
        self,
        events: List[Dict],
        similarity_threshold: float = 0.85
    ) -> List[Dict]:
        """
        Deduplicate events using semantic similarity.
        
        Args:
            events: List of event dictionaries
            similarity_threshold: Events more similar than this are considered duplicates
        
        Returns:
            Deduplicated list of events
        """
        if len(events) <= 1:
            return events
        
        print(f"  → Deduplicating {len(events)} events (threshold: {similarity_threshold})...")
        
        # Create event texts
        event_texts = []
        for event in events:
            parts = [event.get("title", "")]
            location = event.get("location")
            if location:
                # Handle both string and dict locations
                if isinstance(location, dict):
                    location_str = location.get("name") or location.get("address") or str(location)
                    if location_str:
                        parts.append(str(location_str))
                else:
                    parts.append(str(location))
            event_texts.append(" ".join(parts))
        
        # Encode all events
        embeddings = self.model.encode(event_texts, convert_to_tensor=True)
        
        # Compute pairwise similarities
        similarities = util.cos_sim(embeddings, embeddings)
        
        # Find duplicates
        kept_indices = []
        seen = set()
        
        for i in range(len(events)):
            if i in seen:
                continue
            
            kept_indices.append(i)
            
            # Mark similar events as duplicates
            for j in range(i + 1, len(events)):
                if similarities[i][j] > similarity_threshold:
                    seen.add(j)
        
        deduplicated = [events[i] for i in kept_indices]
        
        removed = len(events) - len(deduplicated)
        if removed > 0:
            print(f"  ✓ Removed {removed} duplicate(s)")
        
        return deduplicated
    
    def cluster_events(
        self,
        events: List[Dict],
        num_clusters: int = 5
    ) -> Dict[int, List[Dict]]:
        """
        Cluster events by semantic similarity.
        
        Args:
            events: List of event dictionaries
            num_clusters: Number of clusters to create
        
        Returns:
            Dict mapping cluster_id to list of events
        """
        if len(events) < num_clusters:
            num_clusters = len(events)
        
        print(f"  → Clustering {len(events)} events into {num_clusters} groups...")
        
        # Create event texts
        event_texts = [
            " ".join([
                event.get("title", ""),
                event.get("location", ""),
                event.get("description", "")[:100]
            ])
            for event in events
        ]
        
        # Encode
        embeddings = self.model.encode(event_texts, convert_to_tensor=True)
        
        # Use K-means clustering
        from sklearn.cluster import KMeans
        
        kmeans = KMeans(n_clusters=num_clusters, random_state=42)
        embeddings_np = embeddings.cpu().numpy()
        cluster_labels = kmeans.fit_predict(embeddings_np)
        
        # Group events by cluster
        clusters = {}
        for i, label in enumerate(cluster_labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(events[i])
        
        print(f"  ✓ Created {len(clusters)} clusters")
        
        return clusters
    
    def find_similar_events(
        self,
        query_event: Dict,
        candidate_events: List[Dict],
        top_k: int = 5
    ) -> List[Tuple[Dict, float]]:
        """
        Find events similar to a query event.
        
        Args:
            query_event: Reference event
            candidate_events: Events to search through
            top_k: Number of similar events to return
        
        Returns:
            List of (event, similarity_score) tuples
        """
        # Create text representation
        query_text = " ".join([
            query_event.get("title", ""),
            query_event.get("location", ""),
            query_event.get("description", "")[:100]
        ])
        
        candidate_texts = [
            " ".join([
                event.get("title", ""),
                event.get("location", ""),
                event.get("description", "")[:100]
            ])
            for event in candidate_events
        ]
        
        # Encode
        query_emb = self.model.encode(query_text, convert_to_tensor=True)
        candidate_embs = self.model.encode(candidate_texts, convert_to_tensor=True)
        
        # Compute similarities
        similarities = util.cos_sim(query_emb, candidate_embs)[0]
        
        # Get top K
        top_indices = torch.argsort(similarities, descending=True)[:top_k]
        
        results = [
            (candidate_events[i], float(similarities[i]))
            for i in top_indices
        ]
        
        return results


# Example usage
if __name__ == "__main__":
    print("\n" + "="*80)
    print("Semantic Event Ranker Demo")
    print("="*80 + "\n")
    
    ranker = SemanticEventRanker()
    
    # Sample events
    events = [
        {
            "title": "Boston AI Meetup",
            "location": "Boston, MA",
            "description": "Discussion about artificial intelligence and machine learning"
        },
        {
            "title": "Machine Learning Workshop",
            "location": "Boston, MA",
            "description": "Hands-on workshop about neural networks and deep learning"
        },
        {
            "title": "Python Programming Basics",
            "location": "Boston, MA",
            "description": "Introduction to Python for beginners"
        },
        {
            "title": "Boston AI Meetup",  # Duplicate
            "location": "Boston",
            "description": "AI and ML discussion"
        },
        {
            "title": "Web Development Conference",
            "location": "San Francisco, CA",
            "description": "Learn about React, Vue, and modern web frameworks"
        }
    ]
    
    # Test ranking
    query = "Find AI and machine learning events in Boston"
    print(f"Query: {query}\n")
    
    ranked = ranker.rank_events(query, events)
    print("\nRanked Events:")
    for i, event in enumerate(ranked[:3], 1):
        print(f"{i}. {event['title']} (score: {event['relevance_score']:.3f})")
    
    # Test deduplication
    print("\n" + "-"*80)
    deduplicated = ranker.deduplicate_events(events)
    print(f"\nAfter deduplication: {len(deduplicated)} unique events")
    
    # Test clustering
    print("\n" + "-"*80)
    clusters = ranker.cluster_events(events, num_clusters=2)
    print("\nClusters:")
    for cluster_id, cluster_events in clusters.items():
        print(f"  Cluster {cluster_id}: {len(cluster_events)} events")
        for event in cluster_events:
            print(f"    - {event['title']}")

