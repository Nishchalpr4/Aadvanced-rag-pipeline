"""
Configuration file for Advanced RAG Pipeline
Loads environment variables and sets defaults
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for RAG Pipeline"""
    
    # Groq API Configuration
    GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')
    GROQ_MODEL = os.getenv('GROQ_MODEL', 'mixtral-8x7b-32768')
    
    # Embedding Configuration
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
    
    # Retrieval Configuration
    TOP_K_RESULTS = int(os.getenv('TOP_K_RESULTS', '3'))
    SIMILARITY_THRESHOLD = 0.3
    
    # Document Processing
    CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', '500'))
    CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', '50'))
    
    # Vector Database
    VECTOR_DB_PATH = './vector_db'
    COLLECTION_NAME = 'documents'
    
    @classmethod
    def validate(cls):
        """Validate that required configurations are set"""
        if not cls.GROQ_API_KEY:
            raise ValueError(
                "❌ GROQ_API_KEY not found in .env file!\n"
                "Please create a .env file with your Groq API key.\n"
                "See .env.example for the format."
            )
        print("✅ Configuration loaded successfully!")

# Validate on import
if __name__ != "__main__":
    try:
        Config.validate()
    except ValueError as e:
        print(e)
