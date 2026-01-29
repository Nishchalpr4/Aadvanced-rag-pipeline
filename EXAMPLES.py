"""
HANDS-ON EXAMPLES - Copy & Run These!
Complete working examples you can use immediately
"""

# ==============================================================================
# EXAMPLE 1: BASIC USAGE - Complete Pipeline
# ==============================================================================
"""
The simplest way to use the RAG pipeline
"""

from rag_pipeline import AdvancedRAGPipeline

# 1. Initialize pipeline
pipeline = AdvancedRAGPipeline()

# 2. Prepare your documents
documents = [
    {
        "content": """
        Machine learning is a subset of artificial intelligence that focuses 
        on developing algorithms and statistical models that enable computers 
        to learn from data. Unlike traditional programming where rules are 
        explicitly written, machine learning systems improve their performance 
        through experience and pattern discovery.
        """,
        "metadata": {"source": "ml_guide.pdf", "chapter": "Introduction"}
    },
    {
        "content": """
        Deep learning is a specialized branch of machine learning based on 
        neural networks with multiple layers. It has revolutionized fields 
        like computer vision and natural language processing by automatically 
        discovering hierarchical representations of data.
        """,
        "metadata": {"source": "dl_handbook.pdf", "chapter": "Basics"}
    }
]

# 3. Load documents
pipeline.load_documents(documents)

# 4. Ask questions
queries = [
    "What is machine learning?",
    "Explain deep learning",
    "How does learning differ from traditional programming?"
]

# 5. Get answers
for query in queries:
    result = pipeline.query(query)
    print(f"\nQuestion: {query}")
    print(f"Answer: {result['answer']}")
    print(f"Sources: {result['sources']}")


# ==============================================================================
# EXAMPLE 2: LOAD FROM FILE
# ==============================================================================
"""
Load documents from text files (more realistic scenario)
"""

def load_documents_from_files(file_paths):
    """Load multiple text files into RAG pipeline"""
    documents = []
    for file_path in file_paths:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        documents.append({
            "content": content,
            "metadata": {"source": file_path}
        })
    
    return documents

# Usage:
# files = ["doc1.txt", "doc2.txt", "doc3.txt"]
# documents = load_documents_from_files(files)
# pipeline.load_documents(documents)


# ==============================================================================
# EXAMPLE 3: CUSTOM EMBEDDINGS & SEARCH
# ==============================================================================
"""
Use individual components for more control
"""

from vector_store import VectorStore
from document_processor import DocumentProcessor

# Step 1: Process documents
processor = DocumentProcessor(chunk_size=300, overlap=30)
documents = [
    {"content": "Your document text...", "metadata": {"source": "doc.pdf"}}
]
chunks = processor.process_multiple_documents(documents)

# Step 2: Create vector store
store = VectorStore(model_name='all-MiniLM-L6-v2')
store.add_documents(chunks)

# Step 3: Search
query = "What is your topic?"
results = store.search(query, top_k=3)

# Step 4: Process results
for doc, similarity, metadata in results:
    print(f"Match: {doc[:100]}...")
    print(f"Similarity: {similarity:.2%}")
    print(f"Source: {metadata.get('source')}\n")


# ==============================================================================
# EXAMPLE 4: HYBRID SEARCH
# ==============================================================================
"""
Combine semantic and keyword search for better results
"""

from vector_store import HybridSearch, VectorStore

# Setup
store = VectorStore()
store.add_documents(chunks)

# Create hybrid searcher
hybrid = HybridSearch(store)

# Search with hybrid strategy
# 70% semantic + 30% keyword
results = hybrid.hybrid_search(
    query="machine learning",
    top_k=5,
    semantic_weight=0.7
)

# Results now combine both strategies
for doc, combined_score, metadata in results:
    print(f"Combined score: {combined_score:.2%}")


# ==============================================================================
# EXAMPLE 5: BATCH PROCESSING
# ==============================================================================
"""
Process multiple queries efficiently
"""

queries = [
    "What is machine learning?",
    "How does deep learning work?",
    "What are neural networks?",
    "Explain computer vision",
    "What is NLP?"
]

# Option A: Process one by one
results = []
for query in queries:
    result = pipeline.query(query)
    results.append(result)

# Option B: Batch processing (optimized)
batch_results = pipeline.batch_query(queries)

# Use results
for query, result in zip(queries, batch_results):
    print(f"Q: {query}")
    print(f"A: {result['answer'][:100]}...\n")


# ==============================================================================
# EXAMPLE 6: MANUAL PIPELINE CONTROL
# ==============================================================================
"""
Use pipeline steps manually for fine-grained control
"""

query = "What is machine learning?"

# Step 1: Retrieve relevant documents
retrieved = pipeline.retrieve(query, top_k=3, use_hybrid=False)
print("Retrieved documents:")
for doc, score, metadata in retrieved:
    print(f"  [{score:.2%}] {doc[:50]}... (source: {metadata['source']})")

# Step 2: Optionally filter by threshold
filtered = [(d, s, m) for d, s, m in retrieved if s > 0.7]
print(f"\nAfter filtering (>0.7): {len(filtered)} documents")

# Step 3: Create augmented prompt
augmented_prompt = pipeline.augment(query, filtered)
print(f"\nAugmented prompt length: {len(augmented_prompt)} chars")

# Step 4: Generate answer (optional: adjust temperature)
answer = pipeline.generate(augmented_prompt, temperature=0.5)
print(f"\nAnswer: {answer}")


# ==============================================================================
# EXAMPLE 7: CONFIGURATION CUSTOMIZATION
# ==============================================================================
"""
Adjust pipeline behavior through configuration
"""

# Change configuration in .env:
# EMBEDDING_MODEL=all-mpnet-base-v2  # Better quality (slower)
# TOP_K_RESULTS=5                    # More documents
# CHUNK_SIZE=1000                    # Larger chunks
# GROQ_MODEL=llama2-70b-4096         # Larger LLM

# Then reload:
# from importlib import reload
# import config
# reload(config)


# ==============================================================================
# EXAMPLE 8: FAQ CHATBOT (PRODUCTION EXAMPLE)
# ==============================================================================
"""
Real-world example: Build a FAQ chatbot
"""

class FAQChatbot:
    """FAQ chatbot using RAG"""
    
    def __init__(self, faq_documents):
        self.pipeline = AdvancedRAGPipeline()
        self.pipeline.load_documents(faq_documents)
    
    def ask(self, question):
        """Answer a user question"""
        result = self.pipeline.query(question)
        return {
            'question': question,
            'answer': result['answer'],
            'sources': result['sources'],
            'confidence': result['scores'][0] if result['scores'] else 0
        }
    
    def run_chat_loop(self):
        """Interactive chat"""
        print("FAQ Chatbot started. Type 'quit' to exit.\n")
        
        while True:
            question = input("You: ").strip()
            
            if question.lower() in ['quit', 'exit']:
                print("Goodbye!")
                break
            
            response = self.ask(question)
            print(f"\nBot: {response['answer']}")
            print(f"Confidence: {response['confidence']:.0%}")
            print(f"Source: {response['sources'][0] if response['sources'] else 'Unknown'}\n")

# Usage:
# faq_docs = [...]
# chatbot = FAQChatbot(faq_docs)
# chatbot.run_chat_loop()


# ==============================================================================
# EXAMPLE 9: ERROR HANDLING
# ==============================================================================
"""
Proper error handling in production
"""

def safe_query(pipeline, query, timeout=30):
    """Query with error handling"""
    try:
        result = pipeline.query(query)
        
        # Validate result
        if not result.get('answer'):
            return {
                'success': False,
                'error': 'No answer generated'
            }
        
        return {
            'success': True,
            'answer': result['answer'],
            'sources': result['sources']
        }
    
    except ValueError as e:
        return {
            'success': False,
            'error': f'Configuration error: {str(e)}'
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': f'Unexpected error: {str(e)}'
        }

# Usage:
# result = safe_query(pipeline, "Your question?")
# if result['success']:
#     print(result['answer'])
# else:
#     print(f"Error: {result['error']}")


# ==============================================================================
# EXAMPLE 10: MONITORING & METRICS
# ==============================================================================
"""
Track performance and quality metrics
"""

import time

class RAGMetrics:
    """Track RAG pipeline metrics"""
    
    def __init__(self):
        self.queries_processed = 0
        self.total_response_time = 0
        self.quality_scores = []
    
    def track_query(self, query, result):
        """Track a single query"""
        # Count
        self.queries_processed += 1
        
        # Quality: average similarity score
        avg_quality = sum(result['scores']) / len(result['scores'])
        self.quality_scores.append(avg_quality)
        
        print(f"Query {self.queries_processed}: {query}")
        print(f"  Quality score: {avg_quality:.2%}")
        print(f"  Sources: {len(result['sources'])}")
    
    def report(self):
        """Print metrics report"""
        avg_quality = sum(self.quality_scores) / len(self.quality_scores)
        
        print(f"\nMetrics Report:")
        print(f"  Total queries: {self.queries_processed}")
        print(f"  Average quality: {avg_quality:.2%}")
        print(f"  Quality range: {min(self.quality_scores):.2%} - {max(self.quality_scores):.2%}")

# Usage:
# metrics = RAGMetrics()
# for query in queries:
#     result = pipeline.query(query)
#     metrics.track_query(query, result)
# metrics.report()


# ==============================================================================
# EXAMPLE 11: STREAMING RESPONSES (FOR WEB APPS)
# ==============================================================================
"""
For web applications that need streaming
"""

def stream_answer(pipeline, query):
    """Generator for streaming responses"""
    # Get answer
    result = pipeline.query(query)
    
    # Stream metadata first
    yield f"Searching documents... Found {len(result['sources'])} matches\n"
    
    # Stream answer word by word
    words = result['answer'].split()
    for word in words:
        yield word + " "
        # In real app, small delay for effect: time.sleep(0.05)
    
    # Stream sources at end
    yield f"\n\nSources:\n"
    for source in result['sources']:
        yield f"- {source}\n"

# Usage:
# for chunk in stream_answer(pipeline, query):
#     print(chunk, end='', flush=True)


# ==============================================================================
# EXAMPLE 12: TESTING THE PIPELINE
# ==============================================================================
"""
Unit tests for your RAG pipeline
"""

def test_basic_retrieval():
    """Test that retrieval returns documents"""
    pipeline = AdvancedRAGPipeline()
    
    docs = [
        {"content": "Python is a programming language", "metadata": {"id": "1"}},
        {"content": "JavaScript is used for web development", "metadata": {"id": "2"}}
    ]
    
    pipeline.load_documents(docs)
    result = pipeline.query("What is Python?")
    
    assert result['answer'], "Answer should not be empty"
    assert len(result['sources']) > 0, "Should have sources"
    assert result['scores'][0] > 0, "Similarity score should be positive"
    
    print("✅ Test passed: Basic retrieval works")

def test_multiple_queries():
    """Test multiple queries"""
    pipeline = AdvancedRAGPipeline()
    pipeline.load_documents([...])
    
    queries = ["Q1", "Q2", "Q3"]
    for query in queries:
        result = pipeline.query(query)
        assert result['answer'], f"Query '{query}' failed"
    
    print("✅ Test passed: Multiple queries work")

# Run tests:
# test_basic_retrieval()
# test_multiple_queries()


# ==============================================================================
# EXAMPLE 13: INTEGRATION WITH WEB FRAMEWORK (FLASK)
# ==============================================================================
"""
Integrate RAG pipeline with Flask web server
"""

# from flask import Flask, request, jsonify
# from rag_pipeline import AdvancedRAGPipeline
#
# app = Flask(__name__)
# pipeline = AdvancedRAGPipeline()
# 
# @app.route('/query', methods=['POST'])
# def query():
#     data = request.json
#     question = data.get('question')
#     
#     if not question:
#         return jsonify({'error': 'No question provided'}), 400
#     
#     result = pipeline.query(question)
#     
#     return jsonify({
#         'answer': result['answer'],
#         'sources': result['sources'],
#         'confidence': result['scores'][0] if result['scores'] else 0
#     })
#
# if __name__ == '__main__':
#     app.run(debug=True, port=5000)


# ==============================================================================
# EXAMPLE 14: SAVE AND LOAD PIPELINE STATE
# ==============================================================================
"""
Save/load pipeline for faster startup
"""

import pickle

def save_pipeline(pipeline, filepath):
    """Save pipeline state"""
    state = {
        'documents': pipeline.vector_store.documents,
        'embeddings': pipeline.vector_store.embeddings,
        'metadata': pipeline.vector_store.metadata
    }
    
    with open(filepath, 'wb') as f:
        pickle.dump(state, f)
    
    print(f"Pipeline saved to {filepath}")

def load_pipeline(filepath):
    """Load pipeline state"""
    with open(filepath, 'rb') as f:
        state = pickle.load(f)
    
    pipeline = AdvancedRAGPipeline()
    pipeline.vector_store.documents = state['documents']
    pipeline.vector_store.embeddings = state['embeddings']
    pipeline.vector_store.metadata = state['metadata']
    
    print(f"Pipeline loaded from {filepath}")
    return pipeline

# Usage:
# save_pipeline(pipeline, 'pipeline_state.pkl')
# pipeline = load_pipeline('pipeline_state.pkl')


# ==============================================================================
# That's it! Copy any example and adapt it to your needs!
# ==============================================================================
