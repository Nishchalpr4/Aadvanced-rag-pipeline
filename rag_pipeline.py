"""
Advanced RAG Pipeline with Groq LLM Integration
Complete pipeline from documents to final answer
"""

from typing import List, Dict, Tuple
import os
from config import Config
from document_processor import DocumentProcessor
from vector_store import VectorStore, HybridSearch
from groq import Groq

class AdvancedRAGPipeline:
    """
    Production-ready RAG Pipeline
    
    Workflow:
    ┌─────────────────────────────────────────────────┐
    │  1. DOCUMENT PROCESSING                         │
    │     └─ Load docs → Clean → Chunk               │
    ├─────────────────────────────────────────────────┤
    │  2. EMBEDDING & INDEXING                        │
    │     └─ Convert chunks to vectors → Store       │
    ├─────────────────────────────────────────────────┤
    │  3. RETRIEVAL                                   │
    │     └─ Query embedding → Find similar chunks   │
    ├─────────────────────────────────────────────────┤
    │  4. AUGMENTATION                                │
    │     └─ Combine query + retrieved context       │
    ├─────────────────────────────────────────────────┤
    │  5. GENERATION                                  │
    │     └─ Send to Groq LLM → Get answer          │
    └─────────────────────────────────────────────────┘
    """
    
    def __init__(self):
        """Initialize the RAG pipeline"""
        print("\n" + "=" * 70)
        print("🚀 INITIALIZING ADVANCED RAG PIPELINE")
        print("=" * 70 + "\n")
        
        # Initialize components
        self.doc_processor = DocumentProcessor()
        self.vector_store = VectorStore()
        self.hybrid_search = HybridSearch(self.vector_store)
        
        # Initialize Groq client
        print("🔐 Initializing Groq client...")
        if not Config.GROQ_API_KEY:
            raise ValueError(
                "❌ GROQ_API_KEY not set!\n"
                "Please create a .env file with your API key.\n"
                "See .env.example for the format."
            )
        
        self.groq_client = Groq(api_key=Config.GROQ_API_KEY)
        print(f"✅ Groq client ready! Using model: {Config.GROQ_MODEL}\n")
        
        self.documents_loaded = False
    
    def load_documents(self, documents: List[Dict]) -> None:
        """
        Load and process documents
        
        Args:
            documents: List of dicts with 'content' and optional 'metadata'
        
        Example:
            pipeline.load_documents([
                {
                    'content': 'Long document text...',
                    'metadata': {'source': 'document.pdf', 'date': '2024-01-01'}
                },
                ...
            ])
        """
        print("\n" + "=" * 70)
        print("📚 STEP 1: LOADING DOCUMENTS")
        print("=" * 70 + "\n")
        
        # Process documents into chunks
        all_chunks = self.doc_processor.process_multiple_documents(documents)
        
        print(f"✅ Created {len(all_chunks)} chunks from {len(documents)} documents\n")
        
        # Add chunks to vector store
        print("📚 STEP 2: INDEXING INTO VECTOR STORE")
        print("-" * 70)
        self.vector_store.add_documents(all_chunks)
        
        self.documents_loaded = True
        print(f"\n✅ RAG Pipeline ready with {len(all_chunks)} indexed chunks!\n")
    
    def retrieve(self, query: str, top_k: int = None, use_hybrid: bool = True) -> List[Tuple[str, float, Dict]]:
        """
        RETRIEVAL STEP: Find relevant documents
        
        Args:
            query: User question/query
            top_k: Number of results to retrieve
            use_hybrid: Use hybrid search (semantic + keyword)
        
        Returns:
            List of (document, similarity_score, metadata) tuples
        """
        if not self.documents_loaded:
            raise ValueError("❌ No documents loaded! Call load_documents() first.")
        
        top_k = top_k or Config.TOP_K_RESULTS
        
        if use_hybrid:
            results = self.hybrid_search.hybrid_search(query, top_k=top_k)
        else:
            results = self.vector_store.search(query, top_k=top_k)
        
        return results
    
    def augment(self, query: str, retrieved_docs: List[Tuple[str, float, Dict]]) -> str:
        """
        AUGMENTATION STEP: Create context-augmented prompt
        
        Combines the original query with retrieved documents
        to create a prompt that gives LLM the context it needs
        
        Args:
            query: Original user query
            retrieved_docs: Results from retrieve()
        
        Returns:
            Augmented prompt ready for LLM
        """
        # Format retrieved documents
        context_parts = []
        for i, (doc, score, metadata) in enumerate(retrieved_docs, 1):
            source = metadata.get('source', 'Unknown source')
            context_parts.append(
                f"[Source {i}: {source}]\n{doc}"
            )
        
        context = "\n\n".join(context_parts)
        
        # Create augmented prompt
        augmented_prompt = f"""You are a helpful assistant answering questions based on provided context.

CONTEXT:
{context}

QUESTION: {query}

ANSWER: Based on the context above, provide a clear and concise answer. If the context doesn't contain relevant information, say so."""
        
        return augmented_prompt
    
    def generate(self, augmented_prompt: str, temperature: float = 0.7) -> str:
        """
        GENERATION STEP: Generate answer using Groq LLM
        
        Args:
            augmented_prompt: Prompt created by augment()
            temperature: Controls randomness (0.0 = deterministic, 1.0 = creative)
        
        Returns:
            Generated answer from Groq
        """
        print("\n⏳ Generating answer with Groq LLM...")
        
        try:
            message = self.groq_client.messages.create(
                model=Config.GROQ_MODEL,
                max_tokens=1024,
                temperature=temperature,
                messages=[
                    {
                        "role": "user",
                        "content": augmented_prompt
                    }
                ]
            )
            
            answer = message.content[0].text
            return answer
            
        except Exception as e:
            return f"❌ Error generating response: {str(e)}"
    
    def query(self, query: str, top_k: int = None, use_hybrid: bool = True) -> Dict:
        """
        Complete RAG pipeline in one call
        
        Steps:
        1. Retrieve relevant documents
        2. Augment prompt with context
        3. Generate answer with Groq
        
        Args:
            query: User question
            top_k: Number of documents to retrieve
            use_hybrid: Use hybrid search
        
        Returns:
            Dictionary with:
            - 'answer': Generated answer
            - 'retrieved_docs': Documents used for context
            - 'sources': Metadata about retrieved docs
        
        Example:
            result = pipeline.query("What is machine learning?")
            print(result['answer'])
            for source in result['sources']:
                print(f"Source: {source}")
        """
        print("\n" + "=" * 70)
        print("🔄 RUNNING COMPLETE RAG PIPELINE")
        print("=" * 70)
        print(f"\n📝 Question: {query}\n")
        
        # Step 1: Retrieve
        print("📚 STEP 3: RETRIEVAL")
        print("-" * 70)
        retrieved = self.retrieve(query, top_k=top_k, use_hybrid=use_hybrid)
        
        for i, (doc, score, metadata) in enumerate(retrieved, 1):
            source = metadata.get('source', 'Unknown')
            print(f"{i}. [{score:.2%} relevance] {source}")
            print(f"   {doc[:100]}...\n")
        
        # Step 2: Augment
        print("📚 STEP 4: AUGMENTATION")
        print("-" * 70)
        augmented_prompt = self.augment(query, retrieved)
        print(f"✅ Augmented prompt created ({len(augmented_prompt)} chars)\n")
        
        # Step 3: Generate
        print("📚 STEP 5: GENERATION")
        print("-" * 70)
        answer = self.generate(augmented_prompt)
        print(f"✅ Answer generated\n")
        
        # Compile results
        result = {
            'query': query,
            'answer': answer,
            'retrieved_docs': [doc for doc, _, _ in retrieved],
            'sources': [meta.get('source', 'Unknown') for _, _, meta in retrieved],
            'scores': [score for _, score, _ in retrieved],
            'num_documents_retrieved': len(retrieved)
        }
        
        return result
    
    def batch_query(self, queries: List[str]) -> List[Dict]:
        """Process multiple queries efficiently"""
        results = []
        for query in queries:
            result = self.query(query)
            results.append(result)
        
        return results


def print_result(result: Dict) -> None:
    """Pretty print RAG result"""
    print("\n" + "=" * 70)
    print("📋 FINAL RESULT")
    print("=" * 70)
    print(f"\n❓ Question: {result['query']}\n")
    print(f"💬 Answer:\n{result['answer']}\n")
    print("📚 Sources Used:")
    for i, (source, score) in enumerate(zip(result['sources'], result['scores']), 1):
        print(f"   {i}. {source} (Relevance: {score:.2%})")
    print("\n" + "=" * 70)


# Example usage
if __name__ == "__main__":
    # Create pipeline
    pipeline = AdvancedRAGPipeline()
    
    # Sample documents
    documents = [
        {
            "content": """
            Machine learning is a subset of artificial intelligence that focuses on 
            developing algorithms and statistical models that enable computers to learn 
            from and make decisions based on data. Unlike traditional programming where 
            rules are explicitly written, machine learning systems improve their performance 
            through experience and data patterns.
            """,
            "metadata": {"source": "ML_Guide_Chapter1.pdf"}
        },
        {
            "content": """
            Deep learning is a specialized branch of machine learning based on neural networks 
            with multiple layers (deep networks). It has revolutionized fields like computer 
            vision, natural language processing, and speech recognition by automatically 
            discovering hierarchical representations of data.
            """,
            "metadata": {"source": "DL_Fundamentals.pdf"}
        },
        {
            "content": """
            Natural Language Processing (NLP) is the field of AI concerned with the interactions 
            between computers and human language. It involves tasks like text analysis, translation, 
            sentiment analysis, and question answering. Modern NLP uses deep learning with 
            transformers like BERT and GPT models.
            """,
            "metadata": {"source": "NLP_Handbook.pdf"}
        },
        {
            "content": """
            Python has become the dominant programming language for machine learning and AI 
            development due to its simplicity, extensive libraries like TensorFlow, PyTorch, 
            scikit-learn, and pandas, and strong community support. Most ML practitioners 
            use Python for development and research.
            """,
            "metadata": {"source": "Python_ML_Guide.pdf"}
        },
    ]
    
    # Load documents
    pipeline.load_documents(documents)
    
    # Example queries
    queries = [
        "What is machine learning?",
        "How are Python and machine learning related?",
        "Explain deep learning and its applications"
    ]
    
    # Process queries
    for query in queries:
        result = pipeline.query(query)
        print_result(result)
        print("\n")
