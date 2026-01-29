"""
Vector Store Module
Handles storing and retrieving embeddings using ChromaDB
"""

from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer, util
import numpy as np
from config import Config

class VectorStore:
    """
    Manages vector embeddings and similarity search
    
    This is the core of RAG retrieval!
    
    Workflow:
    1. Convert documents to embeddings (numerical vectors)
    2. Store embeddings and their metadata
    3. For queries: embed query, find similar vectors
    4. Return top-k most similar documents
    """
    
    def __init__(self, model_name: str = None):
        """
        Initialize vector store with embedding model
        
        Args:
            model_name: Name of sentence-transformer model
                       (default: all-MiniLM-L6-v2 - fast, good quality)
        """
        self.model_name = model_name or Config.EMBEDDING_MODEL
        print(f"📦 Loading embedding model: {self.model_name}...")
        self.model = SentenceTransformer(self.model_name)
        print("✅ Model loaded!\n")
        
        # In-memory storage (for simple cases)
        self.documents = []
        self.embeddings = None
        self.metadata = []
    
    def add_documents(self, documents: List[Dict]) -> None:
        """
        Add documents to the vector store
        
        Args:
            documents: List of dicts with 'content' and 'metadata'
                      Example: [
                          {
                              'content': 'Document text...',
                              'metadata': {'source': 'doc1.txt', 'chunk_id': 0}
                          },
                          ...
                      ]
        """
        print(f"📝 Adding {len(documents)} documents...")
        
        # Extract contents for embedding
        contents = [doc['content'] for doc in documents]
        
        # Generate embeddings
        print("⚙️  Generating embeddings...")
        embeddings = self.model.encode(contents, show_progress_bar=True)
        
        # Store
        self.documents = contents
        self.embeddings = embeddings
        self.metadata = [doc.get('metadata', {}) for doc in documents]
        
        print(f"✅ Stored {len(documents)} documents")
        print(f"   Embedding shape: {embeddings.shape}\n")
    
    def search(self, query: str, top_k: int = None) -> List[Tuple[str, float, Dict]]:
        """
        Search for similar documents
        
        Args:
            query: Search query (plain text)
            top_k: Number of results to return
        
        Returns:
            List of (document, similarity_score, metadata) tuples
            Sorted by similarity (highest first)
        
        Example:
            results = vector_store.search("What is machine learning?", top_k=3)
            for doc, score, metadata in results:
                print(f"[{score:.2%}] {doc[:100]}...")
                print(f"   Source: {metadata.get('source')}")
        """
        if top_k is None:
            top_k = Config.TOP_K_RESULTS
        
        if self.embeddings is None or len(self.documents) == 0:
            return []
        
        # Embed the query
        query_embedding = self.model.encode(query)
        
        # Calculate similarities using cosine similarity
        # Cosine similarity measures angle between vectors
        # Range: 0 to 1 (1 = identical)
        similarities = util.pytorch_cos_sim(query_embedding, self.embeddings)[0]
        
        # Get top-k indices
        top_k_indices = np.argsort(-similarities.cpu().numpy())[:top_k]
        
        # Build results
        results = []
        for idx in top_k_indices:
            result = (
                self.documents[idx],           # Document content
                similarities[idx].item(),       # Similarity score
                self.metadata[idx]              # Metadata
            )
            results.append(result)
        
        return results
    
    def search_with_threshold(self, query: str, threshold: float = 0.3,
                             top_k: int = None) -> List[Tuple[str, float, Dict]]:
        """
        Search with minimum similarity threshold
        
        Returns only results with similarity >= threshold
        Useful for filtering out low-quality matches
        """
        results = self.search(query, top_k=100)
        
        # Filter by threshold
        filtered = [
            (doc, score, meta) 
            for doc, score, meta in results 
            if score >= threshold
        ]
        
        # Return top_k of filtered results
        top_k = top_k or Config.TOP_K_RESULTS
        return filtered[:top_k]
    
    def batch_search(self, queries: List[str], top_k: int = None) -> List[List]:
        """
        Search for multiple queries efficiently
        
        More efficient than calling search() multiple times
        """
        results_list = []
        for query in queries:
            results = self.search(query, top_k)
            results_list.append(results)
        
        return results_list
    
    def get_statistics(self) -> Dict:
        """Get statistics about the vector store"""
        if self.embeddings is None:
            return {"documents": 0, "embedding_dimension": 0}
        
        return {
            "total_documents": len(self.documents),
            "embedding_dimension": self.embeddings.shape[1],
            "embedding_shape": self.embeddings.shape,
            "model": self.model_name
        }


class HybridSearch:
    """
    Combines multiple retrieval strategies for better results
    
    Strategies:
    1. Semantic search (embedding-based)
    2. Keyword search (BM25 / exact matching)
    3. Reranking with stricter model
    
    Why hybrid?
    - Semantic: understands meaning ("financial report" ≈ "earnings statement")
    - Keyword: catches exact terms that semantic might miss
    - Together: best of both worlds
    """
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
    
    def keyword_search(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        Simple keyword matching
        
        Scores based on:
        - Number of query words found in document
        - Position of words
        """
        query_words = set(query.lower().split())
        
        scored_docs = []
        for i, doc in enumerate(self.vector_store.documents):
            doc_words = set(doc.lower().split())
            
            # Jaccard similarity (intersection / union)
            intersection = len(query_words & doc_words)
            union = len(query_words | doc_words)
            
            score = intersection / union if union > 0 else 0
            scored_docs.append((doc, score, i))
        
        # Sort by score
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        
        return [(doc, score) for doc, score, _ in scored_docs[:top_k]]
    
    def hybrid_search(self, query: str, top_k: int = 3,
                     semantic_weight: float = 0.7) -> List[Tuple[str, float, Dict]]:
        """
        Combine semantic and keyword search
        
        Args:
            query: Search query
            top_k: Results to return
            semantic_weight: Weight for semantic search (0-1)
                           0.7 means: 70% semantic, 30% keyword
        """
        keyword_weight = 1.0 - semantic_weight
        
        # Semantic search
        semantic_results = self.vector_store.search(query, top_k=10)
        semantic_scores = {doc: score for doc, score, _ in semantic_results}
        
        # Keyword search
        keyword_results = self.keyword_search(query, top_k=10)
        keyword_scores = {doc: score for doc, score in keyword_results}
        
        # Combine scores
        all_docs = set(semantic_scores.keys()) | set(keyword_scores.keys())
        combined_scores = {}
        
        for doc in all_docs:
            sem_score = semantic_scores.get(doc, 0) * semantic_weight
            key_score = keyword_scores.get(doc, 0) * keyword_weight
            combined_scores[doc] = sem_score + key_score
        
        # Sort and return top-k
        sorted_docs = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Get metadata for results
        results = []
        for doc, score in sorted_docs[:top_k]:
            # Find metadata
            idx = self.vector_store.documents.index(doc) if doc in self.vector_store.documents else 0
            metadata = self.vector_store.metadata[idx] if idx < len(self.vector_store.metadata) else {}
            results.append((doc, score, metadata))
        
        return results


# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("VECTOR STORE EXAMPLE")
    print("=" * 70)
    
    # Create store
    store = VectorStore()
    
    # Add sample documents
    documents = [
        {"content": "Machine learning is AI that learns from data", "metadata": {"source": "article1"}},
        {"content": "Deep learning uses neural networks with layers", "metadata": {"source": "article2"}},
        {"content": "NLP helps computers understand text", "metadata": {"source": "article3"}},
        {"content": "Python is popular for ML development", "metadata": {"source": "guide"}},
    ]
    
    store.add_documents(documents)
    
    # Search
    query = "What is machine learning and neural networks?"
    print(f"🔍 Query: {query}\n")
    
    results = store.search(query, top_k=2)
    
    for i, (doc, score, metadata) in enumerate(results, 1):
        print(f"{i}. [Relevance: {score:.2%}] Source: {metadata.get('source')}")
        print(f"   {doc}\n")
    
    # Statistics
    print("\n📊 Vector Store Statistics:")
    print(store.get_statistics())
