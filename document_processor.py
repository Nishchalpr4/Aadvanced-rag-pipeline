"""
Document Processing Module
Handles chunking, cleaning, and preparing documents for RAG
"""

from typing import List, Dict
from config import Config

class DocumentProcessor:
    """
    Processes documents into chunks suitable for RAG
    
    Why chunking?
    - Embedding a 100-page document loses granularity
    - Chunks allow better matching and context
    - Smaller = faster processing
    """
    
    def __init__(self, chunk_size: int = None, overlap: int = None):
        self.chunk_size = chunk_size or Config.CHUNK_SIZE
        self.overlap = overlap or Config.CHUNK_OVERLAP
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        
        Steps:
        1. Remove extra whitespace
        2. Remove special characters (optional)
        3. Normalize line breaks
        """
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def chunk_document(self, document: str, metadata: Dict = None) -> List[Dict]:
        """
        Split a document into overlapping chunks
        
        Args:
            document: The text document to chunk
            metadata: Optional metadata to attach to chunks
        
        Returns:
            List of chunk dictionaries with content and metadata
        
        Example:
            document = "This is a long document..."
            chunks = processor.chunk_document(document, {"source": "guide.txt"})
            # Returns:
            # [
            #   {"content": "This is a long...", "metadata": {...}, "chunk_id": 0},
            #   {"content": "long document...", "metadata": {...}, "chunk_id": 1},
            # ]
        """
        # Clean the document
        document = self.clean_text(document)
        
        # Split into words
        words = document.split()
        
        chunks = []
        chunk_id = 0
        
        # Sliding window approach
        for i in range(0, len(words), self.chunk_size - self.overlap):
            chunk_words = words[i:i + self.chunk_size]
            
            # Skip if chunk is too small
            if len(chunk_words) < 10:
                continue
            
            chunk_text = ' '.join(chunk_words)
            
            chunk_obj = {
                'content': chunk_text,
                'chunk_id': chunk_id,
                'metadata': metadata or {},
                'word_count': len(chunk_words)
            }
            
            chunks.append(chunk_obj)
            chunk_id += 1
        
        return chunks
    
    def process_multiple_documents(self, documents: List[Dict]) -> List[Dict]:
        """
        Process multiple documents
        
        Args:
            documents: List of dicts with 'content' and optional 'metadata'
                      Example: [
                          {"content": "text...", "metadata": {"source": "doc1.txt"}},
                          {"content": "text...", "metadata": {"source": "doc2.txt"}}
                      ]
        
        Returns:
            List of all chunks from all documents
        """
        all_chunks = []
        
        for doc in documents:
            content = doc.get('content', '')
            metadata = doc.get('metadata', {})
            
            chunks = self.chunk_document(content, metadata)
            all_chunks.extend(chunks)
        
        return all_chunks
    
    def split_by_sentences(self, text: str) -> List[str]:
        """
        Alternative: Split by sentences (simpler, context-aware)
        """
        import re
        
        # Split by common sentence endings
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        return [s.strip() for s in sentences if s.strip()]


class SlidingWindowChunker:
    """
    Creates overlapping chunks like a sliding window
    
    Visual example with chunk_size=5, overlap=2:
    
    Text: "The quick brown fox jumps over the lazy dog"
    
    Chunk 1: "The quick brown fox jumps"
    Chunk 2: "brown fox jumps over the"
    Chunk 3: "jumps over the lazy dog"
             ↑↑↑         ↑↑
             overlap     overlap
    """
    
    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk(self, text: str) -> List[str]:
        """Create overlapping chunks"""
        words = text.split()
        chunks = []
        
        stride = self.chunk_size - self.overlap
        
        for i in range(0, len(words), stride):
            chunk = ' '.join(words[i:i + self.chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return chunks


# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("DOCUMENT PROCESSOR EXAMPLE")
    print("=" * 70)
    
    processor = DocumentProcessor(chunk_size=100, overlap=20)
    
    # Sample document
    sample_doc = """
    Machine learning is a subset of artificial intelligence that focuses on 
    developing algorithms and statistical models that can learn from data and 
    make predictions or decisions without being explicitly programmed. 
    
    Deep learning is a specialized branch of machine learning that uses neural 
    networks with multiple layers to learn hierarchical representations of data. 
    
    Natural language processing enables computers to understand, interpret, and 
    generate human language in a meaningful and useful way.
    """
    
    # Process document
    chunks = processor.chunk_document(sample_doc, {"source": "ai_guide.txt"})
    
    print(f"\n✅ Created {len(chunks)} chunks\n")
    
    for i, chunk in enumerate(chunks, 1):
        print(f"Chunk {i} (ID: {chunk['chunk_id']}, Words: {chunk['word_count']}):")
        print(f"  {chunk['content'][:80]}...")
        print()
