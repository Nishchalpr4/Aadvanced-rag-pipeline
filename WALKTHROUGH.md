"""
HANDS-ON WALKTHROUGH - Let's Build RAG Together! 🚀
"""

print("""
╔══════════════════════════════════════════════════════════════════════════╗
║                   ADVANCED RAG PIPELINE - COMPLETE                       ║
║                      Hands-On Walkthrough Guide                          ║
╚══════════════════════════════════════════════════════════════════════════╝

You now have a COMPLETE, PRODUCTION-READY RAG pipeline! Let me explain
each piece and how they work together...

═══════════════════════════════════════════════════════════════════════════
📦 WHAT YOU HAVE
═══════════════════════════════════════════════════════════════════════════

✅ rag_pipeline.py (300+ lines)
   └─ The main orchestrator that ties everything together
   └─ Core class: AdvancedRAGPipeline
   └─ Methods: load_documents(), retrieve(), augment(), generate(), query()

✅ vector_store.py (250+ lines)
   └─ Handles embeddings and similarity search
   └─ Classes: VectorStore, HybridSearch
   └─ Features: Embedding, searching, reranking

✅ document_processor.py (200+ lines)
   └─ Smart document chunking
   └─ Classes: DocumentProcessor, SlidingWindowChunker
   └─ Features: Cleaning, chunking, overlapping

✅ config.py (80+ lines)
   └─ Configuration management
   └─ Loads from .env file
   └─ Validates on startup

✅ example_usage.py (100+ lines)
   └─ Working example: FAQ chatbot
   └─ Interactive query loop
   └─ Shows best practices

✅ Documentation (1000+ lines)
   └─ README.md - Complete guide
   └─ ARCHITECTURE.md - Visual diagrams
   └─ SETUP.md - Step-by-step setup
   └─ This file - Walkthrough

═══════════════════════════════════════════════════════════════════════════
🎯 THE PIPELINE IN SIMPLE TERMS
═══════════════════════════════════════════════════════════════════════════

Think of RAG like a student with a reference book:

Traditional LLM:
  Question → LLM's Memory → Answer
  ❌ Might hallucinate, might be outdated

RAG:
  Question → Search References → Use References → Answer
  ✅ Accurate, sourced, current

Our Pipeline Steps:

1️⃣ DOCUMENT LOADING
   "Here's my knowledge base" (PDFs, text, etc.)
         ↓
   Split into manageable chunks
   Attach metadata (source, date, etc.)

2️⃣ EMBEDDING
   Each chunk → Numerical vector (384 numbers)
   Why? To calculate similarity mathematically

3️⃣ INDEXING
   Store all vectors in memory (or database)
   Ready for fast searching

4️⃣ RETRIEVAL
   User asks: "What is machine learning?"
   Convert question to vector
   Find most similar document chunks
   Return top 3

5️⃣ AUGMENTATION
   Take question + retrieved documents
   Format as: "Here's context. Now answer this question."

6️⃣ GENERATION
   Send to Groq LLM
   LLM reads context + question
   Generates grounded answer

═══════════════════════════════════════════════════════════════════════════
🚀 HOW TO USE IT - SIMPLE EXAMPLE
═══════════════════════════════════════════════════════════════════════════

Step 1: Import
────────────
from rag_pipeline import AdvancedRAGPipeline

Step 2: Create Pipeline
──────────────────────
pipeline = AdvancedRAGPipeline()
# This loads your API key from .env automatically
# This loads the embedding model

Step 3: Prepare Documents
─────────────────────────
documents = [
    {
        "content": "Machine learning is...",
        "metadata": {"source": "ml_guide.pdf"}
    },
    {
        "content": "Deep learning uses...",
        "metadata": {"source": "dl_guide.pdf"}
    }
]

Step 4: Load Documents
─────────────────────
pipeline.load_documents(documents)
# Automatically:
# - Cleans text
# - Chunks into pieces
# - Generates embeddings
# - Indexes for searching

Step 5: Ask Questions
────────────────────
result = pipeline.query("What is machine learning?")

Step 6: Use the Answer
─────────────────────
print(result['answer'])           # The actual answer
print(result['sources'])          # Which docs were used
print(result['scores'])           # Relevance scores

═══════════════════════════════════════════════════════════════════════════
🔍 UNDER THE HOOD - EACH STEP EXPLAINED
═══════════════════════════════════════════════════════════════════════════

STEP 1: Loading Documents
──────────────────────────
Input: [
  {"content": "very long text... (1000 words)", "metadata": {...}}
]

DocumentProcessor.process_multiple_documents() does:
  - Clean: remove extra spaces, normalize
  - Chunk: split into 500-word pieces with 50-word overlap
    → Why overlap? So important info at chunk boundary isn't missed
  - Attach metadata: source, chunk_id, word_count

Output: [
  {"content": "words 0-500", "metadata": {...}, "chunk_id": 0},
  {"content": "words 450-950", "metadata": {...}, "chunk_id": 1},
  {"content": "words 900-1400", "metadata": {...}, "chunk_id": 2},
  ...
]

Result: 1 document → 5-10 chunks (more granular search)


STEP 2: Generating Embeddings
──────────────────────────────
Model: all-MiniLM-L6-v2 (384-dimensional)
Input: "Machine learning is a subset of AI"
Process: Run through neural network
Output: [0.234, 0.891, 0.123, ..., 0.456] (384 numbers)

What do these numbers mean?
- Each number captures one aspect of meaning
- Similar texts have similar numbers
- We use Cosine Similarity to compare

Why 384 numbers?
- Sweet spot between speed and quality
- Enough complexity to capture nuance
- Fast to calculate similarity


STEP 3: Vector Storage
──────────────────────
All embeddings stored as matrix:

Document chunks:        Embeddings:
["text1", "text2",  →  [[0.23, 0.89, ...], (384 nums)
 "text3", "text4"]      [0.21, 0.87, ...],
                        [0.19, 0.92, ...],
                        [0.25, 0.85, ...]]

Metadata stored separately:
[
  {"source": "doc1.pdf", "chunk_id": 0},
  {"source": "doc1.pdf", "chunk_id": 1},
  ...
]


STEP 4: Retrieval - The Search
───────────────────────────────
Query: "What is machine learning?"

Process:
1. Embed query: [0.24, 0.88, ...] (same 384-dim space)

2. Calculate similarity with ALL documents:
   Similarity = Cosine(query_vec, doc1_vec)
   
   Results:
   Doc 1: 0.92  ⭐⭐⭐⭐⭐ (Very similar!)
   Doc 2: 0.45  ⭐⭐      (Not very similar)
   Doc 3: 0.88  ⭐⭐⭐⭐  (Similar)
   Doc 4: 0.12  ⭐       (Not similar)

3. Return top-3 by score:
   [
     ("Machine learning is...", 0.92, {"source": "doc1"}),
     ("... learning systems improve...", 0.88, {"source": "doc3"}),
     ("... algorithms discover patterns...", 0.82, {"source": "doc2"})
   ]


STEP 5: Augmentation - Context Creation
────────────────────────────────────────
Combine retrieved docs with query:

Template:
"""
You are a helpful AI assistant.

CONTEXT FROM KNOWLEDGE BASE:
[Retrieved Document 1]

[Retrieved Document 2]

[Retrieved Document 3]

USER QUESTION: What is machine learning?

Based on the context above, provide a clear answer.
"""

Why this structure?
- Gives LLM relevant information first
- LLM can reference these documents
- Prevents hallucination
- Can cite sources


STEP 6: Generation via Groq
───────────────────────────
Send augmented prompt to Groq:

Request:
{
  "model": "mixtral-8x7b-32768",
  "messages": [
    {
      "role": "user",
      "content": "You are a helpful... [full augmented prompt]"
    }
  ],
  "max_tokens": 1024,
  "temperature": 0.7
}

Groq processes fast using specialized hardware:
- Typically 500-2000ms for full response
- Much faster than regular APIs

Response:
"Machine learning is a subset of artificial intelligence that..."


STEP 7: Return Final Result
────────────────────────────
Result = {
  'answer': 'Generated answer text...',
  'retrieved_docs': ['doc text 1', 'doc text 2', 'doc text 3'],
  'sources': ['doc1.pdf', 'doc3.pdf', 'doc2.pdf'],
  'scores': [0.92, 0.88, 0.82]
}

═══════════════════════════════════════════════════════════════════════════
🎓 KEY CONCEPTS TO UNDERSTAND
═══════════════════════════════════════════════════════════════════════════

EMBEDDINGS
──────────
Text → Numbers that capture meaning

Example:
"The cat sat on the mat"     → [0.23, 0.89, 0.45, ...]
"The dog sat on the mat"     → [0.21, 0.88, 0.46, ...] ← Very similar!
"The spaceship flew to Mars" → [0.92, 0.12, 0.78, ...] ← Very different!

Why it works:
- Neural networks learn semantic relationships
- Similar meanings = similar vectors
- Can calculate distance between vectors


COSINE SIMILARITY
─────────────────
Measures how similar two vectors are (0 = different, 1 = identical)

Imagine vectors as arrows in space:
- 0°: Same direction (similarity = 1.0) Perfect match ✅
- 45°: Similar direction (similarity = 0.7) Good match ✅
- 90°: Perpendicular (similarity = 0.0) No match ❌
- 180°: Opposite (similarity = -1.0) Opposite meaning ❌


CHUNKING & OVERLAP
──────────────────
Why not just embed whole documents?

❌ Whole document:
   Problem: [context at start] [important info buried] [context at end]
            Embedding loses where key info is

✅ Chunks with overlap:
   Chunk 1: [context] [important info] [context] ✓ Key info in middle
   Chunk 2: [context] [important info] ✓ Key info centered
   
Result: Better matching + context preservation


HYBRID SEARCH
─────────────
Combine two strategies:

Semantic Search: Understands meaning
  Q: "machine learning"
  Finds: "artificial intelligence systems that learn from data" (similar meaning!)

Keyword Search: Exact matching
  Q: "machine learning"
  Finds: Documents containing exact phrase "machine learning"

Hybrid: Best of both
  Semantic (70%) + Keyword (30%) = Better results


═══════════════════════════════════════════════════════════════════════════
⚡ COMMON PATTERNS
═══════════════════════════════════════════════════════════════════════════

Pattern 1: Load and Query
─────────────────────────
pipeline = AdvancedRAGPipeline()
pipeline.load_documents(docs)
result = pipeline.query("question")


Pattern 2: Fine-tune Retrieval
──────────────────────────────
# Get documents with high relevance only
docs = pipeline.retrieve(query, top_k=5)
docs = [d for d, score, _ in docs if score > 0.8]


Pattern 3: Batch Processing
───────────────────────────
questions = ["Q1", "Q2", "Q3"]
results = pipeline.batch_query(questions)


Pattern 4: Manual Control
─────────────────────────
query = "Question"
retrieved = pipeline.retrieve(query)
prompt = pipeline.augment(query, retrieved)
answer = pipeline.generate(prompt)


Pattern 5: Use Components Separately
────────────────────────────────────
from vector_store import VectorStore
store = VectorStore()
store.add_documents(docs)
results = store.search("query")


═══════════════════════════════════════════════════════════════════════════
🔧 COMMON CUSTOMIZATIONS
═══════════════════════════════════════════════════════════════════════════

Faster (but lower quality):
  EMBEDDING_MODEL=all-MiniLM-L6-v2  (current - good balance)
  GROQ_MODEL=gemma-7b-it            (smaller LLM)
  CHUNK_SIZE=300                    (smaller chunks)

Better quality (but slower):
  EMBEDDING_MODEL=all-mpnet-base-v2  (slower, 768-dim)
  GROQ_MODEL=llama2-70b-4096         (larger LLM)
  CHUNK_SIZE=1000                    (larger chunks)

More results per query:
  TOP_K_RESULTS=5 (instead of 3)

More creative answers:
  pipeline.generate(prompt, temperature=0.9)

More consistent answers:
  pipeline.generate(prompt, temperature=0.3)


═══════════════════════════════════════════════════════════════════════════
📊 REAL NUMBERS - WHAT TO EXPECT
═══════════════════════════════════════════════════════════════════════════

Latency (Time to get answer):
  Embedding: 50-100ms
  Search: 5-10ms (small corpus)
  LLM: 500-2000ms
  Total: ~600-2100ms (0.6-2.1 seconds)

Quality:
  Good retrieval: similarity score > 0.7
  Decent: 0.5-0.7
  Poor: < 0.3 (usually not useful)

Typical use case: 1000 documents = 5000-10000 chunks
  File size: ~2-5GB on disk
  Memory: ~500MB-1GB for vectors
  Search time: Still 5-10ms


═══════════════════════════════════════════════════════════════════════════
✅ READY TO USE!
═══════════════════════════════════════════════════════════════════════════

Your setup is complete. Here's what to do next:

1. GET YOUR GROQ API KEY
   Visit: https://console.groq.com/keys
   Copy the key (starts with gsk_)

2. CREATE .env FILE
   Copy .env.example contents
   Add your actual API key
   Save as .env

3. RUN QUICKSTART
   python quickstart.py
   (Verifies everything is configured)

4. RUN EXAMPLE
   python example_usage.py
   (See it working with sample data)

5. INTEGRATE INTO YOUR CODE
   from rag_pipeline import AdvancedRAGPipeline
   (Use in your application)

═══════════════════════════════════════════════════════════════════════════

That's it! You have a full production-ready RAG pipeline! 🚀

Questions? Check:
- README.md for complete reference
- ARCHITECTURE.md for visual explanations
- SETUP.md for troubleshooting
- Module docstrings for API details

Happy building! 💪
""")
