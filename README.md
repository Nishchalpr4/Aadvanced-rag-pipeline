# Advanced RAG Pipeline - Complete Guide

## 📋 What You Have

A production-ready RAG (Retrieval-Augmented Generation) pipeline with:
- **Document Processing**: Intelligent chunking and preprocessing
- **Vector Embeddings**: Fast semantic search with sentence-transformers
- **Hybrid Search**: Combining semantic + keyword search
- **Groq LLM Integration**: Ultra-fast inference with Groq API
- **Modular Architecture**: Easy to extend and customize

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Your Groq API Key

Get your free Groq API key:
1. Visit https://console.groq.com/keys
2. Create new API key
3. Copy the key

Create a `.env` file in your project directory:
```
GROQ_API_KEY=your_api_key_here
GROQ_MODEL=mixtral-8x7b-32768
EMBEDDING_MODEL=all-MiniLM-L6-v2
TOP_K_RESULTS=3
```

(See `.env.example` for all options)

### 3. Run the Example
```bash
python example_usage.py
```

---

## 📁 Project Structure

```
advanced-rag-pipeline/
├── rag_pipeline.py           # Main RAG pipeline
├── vector_store.py           # Embedding & search
├── document_processor.py      # Document chunking
├── config.py                 # Configuration management
├── example_usage.py          # Example chatbot
├── requirements.txt          # Dependencies
├── .env.example             # Configuration template
└── data/
    └── knowledge_base.txt   # Sample knowledge base
```

---

## 🔄 How the Pipeline Works

### Step 1: Document Loading
```python
documents = [
    {
        "content": "Your document text...",
        "metadata": {"source": "doc1.pdf"}
    }
]
pipeline.load_documents(documents)
```
**What happens:**
- Documents are cleaned (normalize whitespace)
- Split into overlapping chunks (default: 500 words, 50 word overlap)
- Each chunk gets metadata attached

### Step 2: Embedding & Indexing
```python
# Automatic when you call load_documents()
# Uses: all-MiniLM-L6-v2 (384-dimensional embeddings)
# Fast semantic search on millions of documents
```
**What happens:**
- Each chunk converted to numerical vector (384 numbers)
- Vectors stored in memory (can use vector DB for scale)
- Metadata stored alongside vectors

### Step 3: Retrieval
```python
retrieved = pipeline.retrieve("What is machine learning?", top_k=3)
# Returns: [(document, similarity_score, metadata), ...]
```
**What happens:**
- Query converted to same embedding space
- Cosine similarity calculated to all documents
- Top-K most similar documents returned
- Optional hybrid search combines semantic + keyword

### Step 4: Augmentation
```python
augmented_prompt = pipeline.augment(query, retrieved)
# Creates context-aware prompt for LLM
```
**What happens:**
- Retrieved documents formatted as context
- Combined with original query
- Prompt structured to guide LLM

### Step 5: Generation
```python
answer = pipeline.generate(augmented_prompt)
# Uses Groq API for fast inference
```
**What happens:**
- Augmented prompt sent to Groq
- LLM generates answer based on context
- Response streamed back and returned

### Complete Pipeline (One Call)
```python
result = pipeline.query("What is machine learning?")
# Runs all 5 steps automatically

print(result['answer'])              # Generated answer
print(result['sources'])             # Which documents were used
print(result['scores'])              # Relevance scores
```

---

## �️ Architecture Pipeline

### Complete RAG Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     USER QUESTION                                       │
│                  "What is machine learning?"                            │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 1: EMBEDDING THE QUESTION                                        │
│  ────────────────────────────────                                       │
│  Convert text to numerical vector using embedding model                │
│  Example: "What is machine learning?" → [0.23, 0.89, ..., 0.12]      │
│  (384 numbers representing semantic meaning)                           │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 2: SEARCH VECTOR DATABASE                                        │
│  ──────────────────────────────                                         │
│  Compare question vector with all document vectors                     │
│  Calculate similarity (cosine similarity: 0.0 to 1.0)                  │
│                                                                         │
│  Document A: [0.24, 0.88, ..., 0.14] → Similarity: 0.92 ⭐⭐⭐⭐⭐    │
│  Document B: [0.15, 0.45, ..., 0.67] → Similarity: 0.45 ⭐⭐          │
│  Document C: [0.91, 0.12, ..., 0.33] → Similarity: 0.12 ⭐            │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 3: RETRIEVE TOP-K DOCUMENTS                                      │
│  ────────────────────────────────                                       │
│  Take the most similar documents (default: top 3)                      │
│                                                                         │
│  🥇 Document A (92% match):                                            │
│     "Machine learning is a subset of AI that learns from data..."      │
│                                                                         │
│  🥈 Document E (87% match):                                            │
│     "ML enables systems to improve without explicit programming..."    │
│                                                                         │
│  🥉 Document B (82% match):                                            │
│     "Learning algorithms discover patterns in training data..."        │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 4: CREATE AUGMENTED PROMPT                                       │
│  ──────────────────────────────                                         │
│  Combine original question with retrieved context                      │
│                                                                         │
│  "You are a helpful AI assistant.                                      │
│                                                                         │
│   CONTEXT FROM KNOWLEDGE BASE:                                         │
│   [Document A content]                                                 │
│   [Document E content]                                                 │
│   [Document B content]                                                 │
│                                                                         │
│   USER QUESTION: What is machine learning?                            │
│                                                                         │
│   Based on the context, provide an answer."                           │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 5: SEND TO GROQ LLM                                              │
│  ──────────────────────                                                 │
│  Groq API Request:                                                      │
│  Model: mixtral-8x7b-32768                                             │
│  Input: Augmented prompt (150-200 tokens)                             │
│  Max output: 1024 tokens                                               │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 6: GENERATE ANSWER                                               │
│  ────────────────────────                                               │
│  LLM generates answer grounded in retrieved context                    │
│                                                                         │
│  "Machine learning is a subset of artificial intelligence that        │
│   focuses on developing algorithms and statistical models that        │
│   enable computers to learn from data. Unlike traditional             │
│   programming, ML systems improve their performance through            │
│   experience and pattern discovery in data..."                        │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  STEP 7: RETURN RESULT WITH SOURCES                                    │
│  ──────────────────────────────────                                     │
│  {                                                                      │
│    "answer": "Machine learning is...",                                 │
│    "sources": ["Document A", "Document E", "Document B"],             │
│    "relevance_scores": [0.92, 0.87, 0.82]                            │
│  }                                                                      │
└─────────────────────────────────────────────────────────────────────────┘
                             │
                             ▼
                        USER GETS ANSWER
                     (with sources cited!)
```

### Document Processing Pipeline

```
┌────────────────────────────────────────────┐
│  RAW DOCUMENTS (PDF, TXT, etc.)           │
│  ────────────────────────────────         │
│  Very long: 50+ pages                     │
│  Unstructured: mixed formatting           │
│  Unprocessed: extra whitespace            │
└─────────────┬──────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│  CLEANING                                 │
│  ──────────                               │
│  ✓ Normalize whitespace                   │
│  ✓ Remove special characters              │
│  ✓ Standardize encoding                   │
└─────────────┬──────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│  CHUNKING (Sliding Window)                │
│  ──────────────────────────────           │
│  Size: 500 words per chunk                │
│  Overlap: 50 words                        │
│                                           │
│  Result: 100 chunks instead of 1         │
└─────────────┬──────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│  EMBEDDING (Sentence Transformers)        │
│  ──────────────────────────────────        │
│  Model: all-MiniLM-L6-v2                  │
│  Output: 384-dim vector per chunk         │
│  Storage: In-memory vector store          │
└─────────────┬──────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│  INDEXED & READY FOR RETRIEVAL            │
│  ────────────────────────────────         │
│  100 searchable vectors                   │
│  Metadata preserved per chunk             │
│  Sub-second retrieval (cosine similarity) │
└────────────────────────────────────────────┘
```

---

## �🎯 Configuration Options

In `.env` file:

```
# Groq LLM
GROQ_API_KEY=gsk_...              # Your API key
GROQ_MODEL=mixtral-8x7b-32768     # Fast, free model

# Embeddings
EMBEDDING_MODEL=all-MiniLM-L6-v2  # Fast & good quality

# Retrieval
TOP_K_RESULTS=3                    # Number of docs to retrieve
SIMILARITY_THRESHOLD=0.3           # Min relevance (0-1)

# Document Processing
CHUNK_SIZE=500                     # Words per chunk
CHUNK_OVERLAP=50                   # Overlap between chunks
```

### Models Available in Groq

- **mixtral-8x7b-32768** (default) - Fast, well-balanced
- **llama2-70b-4096** - Large, high quality
- **gemma-7b-it** - Lightweight, instruction-tuned

---

## 📚 Core Classes

### AdvancedRAGPipeline
Main orchestrator class.

```python
pipeline = AdvancedRAGPipeline()

# Load documents
pipeline.load_documents(documents)

# Query with complete pipeline
result = pipeline.query("Your question")

# Or use individual steps
retrieved = pipeline.retrieve(query)
augmented = pipeline.augment(query, retrieved)
answer = pipeline.generate(augmented)
```

### VectorStore
Handles embeddings and similarity search.

```python
from vector_store import VectorStore

store = VectorStore()
store.add_documents(documents)

# Simple search
results = store.search(query, top_k=3)

# With threshold
results = store.search_with_threshold(query, threshold=0.5)

# Get statistics
stats = store.get_statistics()
```

### HybridSearch
Combines semantic + keyword search.

```python
from vector_store import HybridSearch

hybrid = HybridSearch(vector_store)

# Semantic (70%) + Keyword (30%)
results = hybrid.hybrid_search(
    query="machine learning",
    top_k=5,
    semantic_weight=0.7
)
```

### DocumentProcessor
Chunks documents intelligently.

```python
from document_processor import DocumentProcessor

processor = DocumentProcessor(
    chunk_size=500,      # Words
    overlap=50           # Words
)

chunks = processor.chunk_document(
    document="Long text...",
    metadata={"source": "doc.pdf"}
)
```

---

## 💡 Key Concepts Explained

### Embeddings
Text → Numerical vectors (e.g., 384 numbers)

**Why?**
- Can calculate similarity: vectors close together = similar meaning
- Fast comparison with millions of documents
- Semantic understanding: "cat" & "kitten" have similar vectors

**Example:**
```
"Paris is the capital of France"
                ↓ (embed)
[0.234, 0.891, 0.123, ..., 0.456]  (384 numbers)

"The capital of France is Paris"
                ↓ (embed)
[0.235, 0.889, 0.121, ..., 0.458]  (very similar!)
```

### Cosine Similarity
Measures how similar two vectors are (0 = different, 1 = identical)

```
Similarity = dot_product(vec1, vec2) / (||vec1|| * ||vec2||)
Range: 0.0 to 1.0
```

### Chunking
Splitting documents into manageable pieces

**Why chunking?**
- Large document embedding loses granularity
- Chunks allow precise matching
- Can be combined with metadata for filtering

**Visual:**
```
Long Document (10,000 words)
           ↓
    [0.0-0.5: "Introduction to ML..."]
    [0.5-1.0: "Deep learning concepts..."]
    [1.0-1.5: "Neural networks..."]
    ...
```

### Hybrid Search
Two search strategies for better results

**Semantic Search:**
- Understands meaning
- "What is the capital of France?" ≈ "Tell me France's capital"
- Great for understanding intent

**Keyword Search:**
- Exact term matching
- "machine learning" finds docs with those exact words
- Misses synonyms but reliable

**Hybrid = Best of Both**
```
Combined Score = (0.7 × semantic) + (0.3 × keyword)
```

---

## 🔧 Customization Examples

### Change the Embedding Model
```python
# Slower but higher quality
store = VectorStore(model_name='all-mpnet-base-v2')

# Very fast, lower quality
store = VectorStore(model_name='all-MiniLM-L6-v2')
```

### Custom Chunk Size
```python
processor = DocumentProcessor(
    chunk_size=300,    # Smaller chunks
    overlap=30         # Smaller overlap
)
```

### Use Different Groq Model
```
GROQ_MODEL=llama2-70b-4096
```

### Batch Processing
```python
queries = ["Q1", "Q2", "Q3"]
results = pipeline.batch_query(queries)
```

### Control Answer Generation
```python
# More deterministic (follow sources closely)
answer = pipeline.generate(prompt, temperature=0.3)

# More creative
answer = pipeline.generate(prompt, temperature=0.9)
```

---

## 🚨 Troubleshooting

### Error: "GROQ_API_KEY not found"
**Solution:** Create `.env` file with your API key
```
GROQ_API_KEY=gsk_...
```

### Error: "Module not found"
**Solution:** Install dependencies
```bash
pip install -r requirements.txt
```

### No documents returned
**Reason:** Low similarity scores
**Solutions:**
- Lower similarity threshold
- Use better embedding model
- Improve document quality/clarity
- Use hybrid search instead of semantic-only

### Slow retrieval
**Solution:** With many documents, use vector database
```python
# Instead of in-memory VectorStore, use:
# - Pinecone (managed, easiest)
# - ChromaDB (open source)
# - Weaviate (powerful)
# - FAISS (fast, local)
```

### Hallucinations in answers
**Solutions:**
- Better document retrieval (improve chunks)
- Lower LLM temperature
- Use stricter reranking
- Add source grounding to prompt

---

## 📈 Scaling to Production

### For Millions of Documents
Replace in-memory VectorStore with:

```python
# Option 1: Pinecone (easiest)
import pinecone
index = pinecone.Index("documents")
index.upsert(vectors=[(id, embedding, metadata)])

# Option 2: ChromaDB (flexible)
import chromadb
client = chromadb.Client()
collection = client.create_collection("documents")
collection.add(embeddings=embs, documents=docs)

# Option 3: Weaviate (production-grade)
import weaviate
client = weaviate.Client("http://localhost:8080")
```

### For High Throughput
```python
# Use async/batch processing
import asyncio
results = await asyncio.gather(
    pipeline.query(q) for q in queries
)
```

### For Monitoring
```python
# Track retrieval quality
for query, retrieved in zip(queries, results):
    similarity = retrieved[0]['score']
    print(f"Query: {query}, Top match: {similarity:.2%}")

# Track generation quality
# (Implement ROUGE, BERTScore, or human evaluation)
```

---

## 🎓 Learning Path

1. **Start here**: Read this guide
2. **Run example**: `python example_usage.py`
3. **Understand components**: Read individual module docs
4. **Experiment**: Change config, try different queries
5. **Customize**: Modify pipeline for your use case
6. **Scale**: Use vector database for production

---

## 📚 Further Reading

- [Sentence Transformers Docs](https://www.sbert.net/)
- [Groq API Docs](https://console.groq.com/docs)
- [RAG Best Practices](https://arxiv.org/abs/2312.10997)
- [Vector Databases Comparison](https://www.sbert.net/docs/usage/semantic_search.html)

---

## 🤝 Common Use Cases

### Customer Support Chatbot
- Load FAQ documents
- Answer customer questions
- Provide relevant sources

### Research Assistant
- Index papers/articles
- Answer research questions
- Find relevant citations

### Code Documentation Query
- Index codebase documentation
- Answer technical questions
- Provide code examples

### Internal Knowledge Base
- Index company policies
- Answer employee questions
- Ensure consistency

### Medical Information
- Index medical documents
- Provide evidence-based answers
- Track sources (important for liability!)

---

## ✅ Checklist for Production

- [ ] Groq API key secured (use environment variables)
- [ ] Knowledge base updated and tested
- [ ] Document chunking optimized for domain
- [ ] Embedding model chosen (speed vs quality)
- [ ] Retrieval threshold tuned
- [ ] Answer generation reviewed for accuracy
- [ ] Logging and monitoring in place
- [ ] Error handling for API failures
- [ ] Rate limiting configured
- [ ] User feedback mechanism
- [ ] Regular knowledge base updates

---

## 💬 Support

For issues or questions:
1. Check Troubleshooting section above
2. Review module documentation (docstrings)
3. Check Groq API status
4. Verify .env configuration

Happy building! 🚀
