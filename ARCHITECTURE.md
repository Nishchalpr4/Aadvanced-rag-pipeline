# RAG Pipeline Architecture - Visual Guide

## Complete Pipeline Flow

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

## Document Processing Pipeline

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
│  ┌──────────────────────────────┐        │
│  │ Chunk 0 (words 0-500)        │        │
│  └──────────────┬───────────────┘        │
│                 │ ← 50-word overlap      │
│  ┌──────────────▼───────────────┐        │
│  │ Chunk 1 (words 450-950)      │        │
│  └──────────────┬───────────────┘        │
│                 │ ← 50-word overlap      │
│  ┌──────────────▼───────────────┐        │
│  │ Chunk 2 (words 900-1400)     │        │
│  └──────────────────────────────┘        │
│                                           │
│  Result: 100 chunks instead of 1         │
└─────────────┬──────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│  EMBEDDING (Sentence Transformers)        │
│  ──────────────────────────────────        │
│  Model: all-MiniLM-L6-v2                  │
│  Output dimension: 384                    │
│                                           │
│  Chunk 0 → [0.23, 0.89, ..., 0.12]      │
│  Chunk 1 → [0.21, 0.91, ..., 0.14]      │
│  Chunk 2 → [0.18, 0.85, ..., 0.10]      │
│  ...                                      │
└─────────────┬──────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│  VECTOR STORE (Indexing)                  │
│  ─────────────────────────────            │
│  Stored in memory or database             │
│  Ready for similarity search              │
│  100 chunks × 384 dimensions              │
│  = 38,400 numbers indexed                 │
└────────────────────────────────────────────┘
```

## Search Mechanism (Cosine Similarity)

```
Vector Space (simplified to 2D):

                    ↑ Dimension 2
                    │
         "machine"  │      "neural"
           (0.2)    │        (0.1)
             •      │        •
             │\     │       /│
             │ \    │      / │
             │  \   │     /  │
        ─────┼───•──┼────────┼───→ Dimension 1
             │  /   │     \  │
             │ /    │      \ │
             │/     │       \│
          "cat"  "learning" "network"
          (0.8)   (0.7)     (0.6)

Query vector (blue dot) is close to "learning" and "machine"
                                            ↓
                      Calculate angle between vectors
                      → Cosine similarity = 0.92 ✅
                      → Good match!

Query vector is far from "cat"
                        ↓
                      Large angle between vectors
                      → Cosine similarity = 0.15 ❌
                      → Poor match
```

## Similarity Score Interpretation

```
Cosine Similarity Scale:

1.0 ━━━━━━━━━━━━━━━━━━━ Perfect match (identical vectors)
                │ Perfect
0.9 ━━━━━━━━━━━┿━━━━━━━ Excellent match
                │ Excellent
0.8 ━━━━━━━━━━━┿━━━━━━━ Very good match
                │ Very Good
0.7 ━━━━━━━━━━━┿━━━━━━━ Good match
                │ Good
0.6 ━━━━━━━━━━━┿━━━━━━━ Decent match
                │ Acceptable
0.5 ━━━━━━━━━━━┿━━━━━━━ Marginal match
                │ Marginal
0.4 ━━━━━━━━━━━┿━━━━━━━ Weak match
                │ Weak
0.3 ━━━━━━━━━━━┿━━━━━━━ Poor match
                │ Poor
0.2 ━━━━━━━━━━━┿━━━━━━━ Very poor match
                │ Very Poor
0.1 ━━━━━━━━━━━┿━━━━━━━ Extremely poor match
                │ Minimal
0.0 ━━━━━━━━━━━┿━━━━━━━ Completely unrelated (90° angle)
                  No relevance

Typical Configuration:
- Retrieve top-3 (usually 0.7-0.95 score)
- Threshold: 0.3 minimum (filter very poor matches)
- Good range for answers: 0.6-1.0
```

## Embedding Model Comparison

```
Model                  Speed      Quality    Dimensions    Use Case
────────────────────────────────────────────────────────────────────
all-MiniLM-L6-v2      ⭐⭐⭐⭐⭐   ⭐⭐⭐⭐   384          Fast semantic search
                                                           (good balance)

all-mpnet-base-v2     ⭐⭐⭐      ⭐⭐⭐⭐⭐   768          High-quality retrieval
                                                           (slower, better)

sentence-t5-base      ⭐⭐⭐      ⭐⭐⭐⭐   768          Good general purpose
                                                           
multi-qa-MiniLM-L6    ⭐⭐⭐⭐⭐   ⭐⭐⭐⭐   384          Perfect for Q&A
                                                           
bge-small-en-v1.5     ⭐⭐⭐⭐    ⭐⭐⭐⭐   384          BGE models are SOTA
```

## Hybrid Search Architecture

```
Query: "machine learning algorithms"

         ┌─────────────────────────────────────┐
         │  HYBRID SEARCH ENGINE               │
         └────┬────────────────────────────┬───┘
              │                            │
              ▼                            ▼
    ┌──────────────────┐      ┌─────────────────────┐
    │ SEMANTIC SEARCH  │      │ KEYWORD SEARCH      │
    │ (70% weight)     │      │ (30% weight)        │
    └────┬─────────────┘      └────┬────────────────┘
         │                         │
         │ Embeddings & Cosine    │ Exact word matching
         │ Similarity             │ & word overlap
         │                        │
         │ Document A: 0.92       │ Document A: 0.95
         │ Document E: 0.87       │ Document C: 0.80
         │ Document B: 0.82       │ Document E: 0.70
         │                        │
         └────┬──────────────┬────┘
              │              │
              ▼              ▼
    ┌──────────────────────────────────┐
    │ COMBINE & RERANK                 │
    │ (0.7 × 0.92) + (0.3 × 0.95)    │
    │ = 0.644 + 0.285 = 0.929        │
    └────┬─────────────────────────────┘
         │
         ▼
    Final Ranking:
    1. Document A: 0.929 ⭐⭐⭐⭐⭐
    2. Document E: 0.883 ⭐⭐⭐⭐
    3. Document C: 0.738 ⭐⭐⭐
```

## Data Flow Diagram

```
                    ┌─────────────────────────┐
                    │  load_documents()       │
                    │  [documents]            │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │ DocumentProcessor       │
                    │ - Clean text            │
                    │ - Chunk (500/50)        │
                    │ - Add metadata          │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │ [chunks with metadata]  │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │ VectorStore.add_docs()  │
                    │ - Generate embeddings   │
                    │ - Store vectors         │
                    │ - Index metadata        │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
         ┌──────────│ Ready for search        │
         │          └────────────────────────┘
         │
         │  retrieve()
         │
         ▼
    ┌─────────────────────────────┐
    │ User Query                  │
    └────────────┬────────────────┘
                 │
    ┌────────────▼─────────────┐
    │ Embed query + Search DB  │
    │ Find top-K similar docs  │
    └────────────┬─────────────┘
                 │
    ┌────────────▼──────────────────────┐
    │ [doc1, doc2, doc3] with scores    │
    └────────────┬──────────────────────┘
                 │
    ┌────────────▼──────────────────────┐
    │ augment()                          │
    │ Create context + question prompt   │
    └────────────┬──────────────────────┘
                 │
    ┌────────────▼──────────────────────┐
    │ Groq API Request                  │
    │ - Model: mixtral-8x7b             │
    │ - Input: augmented prompt         │
    └────────────┬──────────────────────┘
                 │
    ┌────────────▼──────────────────────┐
    │ LLM Processing                    │
    │ (Ultra-fast Groq inference)       │
    └────────────┬──────────────────────┘
                 │
    ┌────────────▼──────────────────────┐
    │ Generated Answer                  │
    └────────────┬──────────────────────┘
                 │
    ┌────────────▼──────────────────────┐
    │ Return Result                     │
    │ - answer: "..."                   │
    │ - sources: [doc1, doc2, doc3]    │
    │ - scores: [0.92, 0.87, 0.82]    │
    └───────────────────────────────────┘
```

## Configuration Flow

```
.env File
  ├─ GROQ_API_KEY ────────────┐
  ├─ GROQ_MODEL               │
  ├─ EMBEDDING_MODEL          │
  ├─ TOP_K_RESULTS            │
  ├─ CHUNK_SIZE               │
  └─ CHUNK_OVERLAP            │
                              │
                              ▼
                        config.py
                        Config class
                              │
                    ┌─────────┼─────────┐
                    │         │         │
                    ▼         ▼         ▼
            DocumentProcessor VectorStore AdvancedRAGPipeline
```

## Performance Metrics

```
Component              Time (typical)    Throughput
─────────────────────────────────────────────────────
Query Embedding        50-100ms          10-20 q/s
Vector Search (1000)   5-10ms            100-200 q/s
Document Embedding     50ms/chunk        20 chunks/s
Groq LLM Inference     500-2000ms        1-2 answers/s
─────────────────────────────────────────────────────
Total E2E Time         600-2200ms        0.5-1.7 ans/s

With optimization:
- Batch embeddings:    10x faster
- Vector DB (Pinecone): 100x faster on search
- Cached embeddings:   2x faster on repeated queries
```

This visual guide should help you understand how each component works together!
