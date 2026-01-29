"""
SETUP INSTRUCTIONS - Step by Step
Run this guide to get your RAG pipeline working!
"""

# ==============================================================================
# STEP 0: PREREQUISITES
# ==============================================================================
# Ensure you have:
# - Python 3.8+ installed
# - pip (Python package manager)
# - Groq API key (free from https://console.groq.com/keys)

# To check Python version:
# python --version


# ==============================================================================
# STEP 1: INSTALL DEPENDENCIES
# ==============================================================================
# Run in terminal:
# pip install -r requirements.txt

# This installs:
# - sentence-transformers    (embeddings)
# - groq                      (LLM API)
# - python-dotenv            (configuration)
# - numpy                     (numerical computing)
# - chromadb                  (vector database - optional)


# ==============================================================================
# STEP 2: GET YOUR GROQ API KEY
# ==============================================================================
# 1. Visit: https://console.groq.com/keys
# 2. Sign up (free account)
# 3. Click "Create API Key"
# 4. Copy the key (starts with 'gsk_')
# 5. Keep it safe! Don't share it!


# ==============================================================================
# STEP 3: CREATE .env FILE
# ==============================================================================
# Create a file named ".env" in your project folder with:

# GROQ_API_KEY=gsk_YOUR_KEY_HERE
# GROQ_MODEL=mixtral-8x7b-32768
# EMBEDDING_MODEL=all-MiniLM-L6-v2
# TOP_K_RESULTS=3
# CHUNK_SIZE=500
# CHUNK_OVERLAP=50

# DO NOT:
# - Commit .env to git
# - Share your API key
# - Use the key in production without proper secrets management


# ==============================================================================
# STEP 4: VERIFY SETUP
# ==============================================================================
# Run:
# python quickstart.py

# This checks:
# ✓ Dependencies installed
# ✓ .env file configured
# ✓ Groq API key valid


# ==============================================================================
# STEP 5: RUN THE EXAMPLE
# ==============================================================================
# Run:
# python example_usage.py

# Expected output:
# - Loads knowledge base
# - Processes documents into chunks
# - Generates embeddings
# - Processes example queries
# - Interactive mode for your questions


# ==============================================================================
# STEP 6: USE IN YOUR CODE
# ==============================================================================

from rag_pipeline import AdvancedRAGPipeline

# Initialize
pipeline = AdvancedRAGPipeline()

# Load your documents
documents = [
    {
        "content": "Your document content here...",
        "metadata": {"source": "doc1.txt"}
    }
]
pipeline.load_documents(documents)

# Query
result = pipeline.query("Your question here?")

# Access results
print(result['answer'])
print(result['sources'])
print(result['scores'])


# ==============================================================================
# COMMON ISSUES & SOLUTIONS
# ==============================================================================

# Issue 1: "ModuleNotFoundError: No module named 'groq'"
# Solution: pip install groq

# Issue 2: "GROQ_API_KEY not found in .env file"
# Solution: 
#   1. Create .env file
#   2. Add your API key from https://console.groq.com/keys
#   3. Don't include < or > in the key

# Issue 3: "Connection error / API timeout"
# Solution:
#   1. Check internet connection
#   2. Verify API key is valid
#   3. Check Groq status: https://status.groq.com

# Issue 4: "No documents returned / Low relevance"
# Solution:
#   1. Improve document quality
#   2. Use better embedding model: all-mpnet-base-v2
#   3. Lower TOP_K_RESULTS threshold
#   4. Enable hybrid search in config

# Issue 5: "Slow performance"
# Solution:
#   1. Use smaller embedding model: DistilBERT
#   2. Reduce CHUNK_SIZE (e.g., 200 instead of 500)
#   3. For large scale: use vector database (Pinecone, ChromaDB, Weaviate)


# ==============================================================================
# PROJECT STRUCTURE
# ==============================================================================

# advanced-rag-pipeline/
# ├── rag_pipeline.py              # Main RAG pipeline
# ├── vector_store.py              # Vector embeddings & search
# ├── document_processor.py         # Document chunking
# ├── config.py                    # Configuration loader
# ├── example_usage.py             # Example chatbot
# ├── quickstart.py                # Setup verification
# ├── SETUP.md                     # This file
# ├── README.md                    # Complete guide
# ├── ARCHITECTURE.md              # Visual diagrams
# ├── requirements.txt             # Python dependencies
# ├── .env.example                 # Configuration template
# └── data/
#     └── knowledge_base.txt       # Sample documents


# ==============================================================================
# NEXT STEPS AFTER BASIC SETUP
# ==============================================================================

# 1. Load your own documents
#    Replace sample documents with your knowledge base

# 2. Tune configuration
#    Adjust CHUNK_SIZE, TOP_K_RESULTS, embedding model

# 3. Add more features
#    - Document filtering
#    - Query expansion
#    - Reranking
#    - Caching

# 4. Scale to production
#    - Use vector database (Pinecone)
#    - Add logging/monitoring
#    - Implement rate limiting
#    - Add authentication

# 5. Evaluate & improve
#    - Test answer quality
#    - Track retrieval metrics
#    - Get user feedback
#    - Iterate on knowledge base


# ==============================================================================
# FILE DESCRIPTIONS
# ==============================================================================

# rag_pipeline.py
# ├─ AdvancedRAGPipeline: Main class orchestrating the pipeline
# ├─ Methods:
# │  ├─ load_documents(): Load and process documents
# │  ├─ retrieve(): Find relevant documents
# │  ├─ augment(): Create context-aware prompt
# │  ├─ generate(): Call Groq LLM
# │  └─ query(): Complete pipeline in one call
# └─ print_result(): Format and display results

# vector_store.py
# ├─ VectorStore: Store and search embeddings
# │  ├─ add_documents(): Add documents to index
# │  ├─ search(): Find similar documents
# │  └─ get_statistics(): Show store info
# ├─ HybridSearch: Combine semantic + keyword search
# │  ├─ keyword_search(): Find by exact terms
# │  └─ hybrid_search(): Combine both strategies
# └─ Utility functions for similarity calculation

# document_processor.py
# ├─ DocumentProcessor: Chunk documents intelligently
# │  ├─ clean_text(): Normalize document
# │  ├─ chunk_document(): Split into chunks
# │  └─ process_multiple_documents(): Batch processing
# ├─ SlidingWindowChunker: Alternative chunking approach
# └─ Preprocessing functions

# config.py
# ├─ Config class: Central configuration
# │  ├─ GROQ_API_KEY: Your API key
# │  ├─ GROQ_MODEL: Which model to use
# │  ├─ EMBEDDING_MODEL: Which embedding model
# │  ├─ TOP_K_RESULTS: Documents to retrieve
# │  └─ CHUNK_SIZE: Size of document chunks
# └─ validate(): Check configuration on startup

# example_usage.py
# ├─ load_knowledge_base_from_file(): Load from .txt file
# ├─ main(): Run example FAQ chatbot
# └─ Interactive Q&A loop


# ==============================================================================
# CONFIGURATION REFERENCE
# ==============================================================================

# GROQ_API_KEY
#   Your Groq API key from https://console.groq.com/keys
#   Format: gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
#   Keep private!

# GROQ_MODEL
#   Which LLM to use for generation
#   Options:
#   - mixtral-8x7b-32768    (fast, free tier - RECOMMENDED)
#   - llama2-70b-4096       (slower, better quality)
#   - gemma-7b-it           (very fast, simpler)

# EMBEDDING_MODEL
#   Which model for text embeddings
#   Trade-offs (speed vs quality):
#   - all-MiniLM-L6-v2     (⭐⭐⭐⭐⭐ RECOMMENDED - fast & good)
#   - all-mpnet-base-v2    (⭐⭐⭐⭐⭐ slow but best quality)
#   - multi-qa-MiniLM-L6   (⭐⭐⭐⭐⭐ best for Q&A)
#   - bge-small-en-v1.5    (⭐⭐⭐⭐⭐ SOTA, very good)

# TOP_K_RESULTS
#   Number of documents to retrieve (default: 3)
#   More = broader context but more tokens to LLM
#   Typical: 2-5 documents

# CHUNK_SIZE
#   Words per chunk (default: 500)
#   Smaller = more chunks, better matching
#   Larger = less chunks, more context
#   Typical: 300-1000 words

# CHUNK_OVERLAP
#   Words overlapping between chunks (default: 50)
#   Prevents missing context at boundaries
#   Typical: 5-10% of chunk size


# ==============================================================================
# TROUBLESHOOTING CHECKLIST
# ==============================================================================

# ❌ Python not found
# ✅ Install Python from python.org

# ❌ pip not found
# ✅ Python should include pip. Try: python -m pip install -r requirements.txt

# ❌ Requirements installation fails
# ✅ Try: pip install --upgrade pip
# ✅ Check internet connection
# ✅ Try installing packages individually: pip install groq

# ❌ .env file not found
# ✅ Create it in the project root directory
# ✅ Copy contents from .env.example
# ✅ Replace API_KEY with your actual key

# ❌ API key error
# ✅ Get key from: https://console.groq.com/keys
# ✅ Check no extra spaces in .env
# ✅ Key should start with "gsk_"

# ❌ "Connection refused" error
# ✅ Check internet connection
# ✅ Check Groq service status
# ✅ Try again in a moment (might be temporary)

# ❌ Poor quality answers
# ✅ Check retrieved documents are relevant
# ✅ Lower SIMILARITY_THRESHOLD in config.py
# ✅ Increase CHUNK_SIZE for more context
# ✅ Use better embedding model (all-mpnet-base-v2)
# ✅ Improve source documents (quality in, quality out)

# ❌ Slow performance
# ✅ Reduce number of documents
# ✅ Use smaller chunks (CHUNK_SIZE=300)
# ✅ Use faster embedding model
# ✅ For large scale: implement caching, use vector DB


# ==============================================================================
# LEARNING RESOURCES
# ==============================================================================

# Read in order:
# 1. README.md - Get overview and key concepts
# 2. ARCHITECTURE.md - Understand the pipeline visually
# 3. This file (SETUP.md) - Follow setup steps
# 4. Check individual module docstrings for API reference
# 5. Experiment with example_usage.py
# 6. Read relevant papers for deep learning (see links in README)


# ==============================================================================
# GETTING HELP
# ==============================================================================

# 1. Check module docstrings: help(AdvancedRAGPipeline)
# 2. Check example_usage.py for usage patterns
# 3. Read error messages carefully (they're helpful!)
# 4. Check Groq documentation: https://console.groq.com/docs
# 5. Check Sentence Transformers: https://www.sbert.net
# 6. Search relevant GitHub issues
# 7. Ask in AI/ML communities (Reddit, Discord, etc.)


# ==============================================================================
# READY TO START?
# ==============================================================================

# Run this in your terminal:
# python quickstart.py

# Then run the example:
# python example_usage.py

# Then integrate into your code!

# Welcome to RAG! 🚀
