"""
QUICK START SCRIPT - Get running in 2 minutes!
"""

import os
import sys

def check_env_file():
    """Check if .env file exists and has API key"""
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("\n📝 Creating .env file...")
        print("Please paste the template below into a new .env file:\n")
        print("-" * 70)
        
        with open('.env.example', 'r') as f:
            print(f.read())
        
        print("-" * 70)
        print("\n1. Create a new file named '.env' in this directory")
        print("2. Paste the content above")
        print("3. Replace 'your_groq_api_key_here' with your actual API key")
        print("4. Get your key from: https://console.groq.com/keys\n")
        return False
    
    # Check if API key is set
    with open('.env', 'r') as f:
        content = f.read()
        if 'your_groq_api_key_here' in content or 'GROQ_API_KEY=' not in content:
            print("❌ Groq API key not configured in .env file!")
            print("   Replace 'your_groq_api_key_here' with your actual key\n")
            return False
    
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required = ['sentence_transformers', 'groq', 'python-dotenv']
    missing = []
    
    for package in required:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print("❌ Missing dependencies:")
        for pkg in missing:
            print(f"   - {pkg}")
        print("\n📦 Install with: pip install -r requirements.txt\n")
        return False
    
    return True

def main():
    """Quick start checks"""
    print("\n" + "=" * 70)
    print("🚀 ADVANCED RAG PIPELINE - QUICK START")
    print("=" * 70 + "\n")
    
    # Check 1: Dependencies
    print("1️⃣  Checking dependencies...")
    if not check_dependencies():
        print("\n⏸️  Please install dependencies and try again.\n")
        sys.exit(1)
    print("   ✅ All dependencies installed!\n")
    
    # Check 2: Environment configuration
    print("2️⃣  Checking configuration...")
    if not check_env_file():
        print("\n⏸️  Please configure .env and try again.\n")
        sys.exit(1)
    print("   ✅ Configuration ready!\n")
    
    # All checks passed
    print("=" * 70)
    print("✅ READY TO GO!")
    print("=" * 70 + "\n")
    
    print("📚 Next steps:\n")
    print("Option 1 - Run the example chatbot:")
    print("   python example_usage.py\n")
    
    print("Option 2 - Use in your code:")
    print("   from rag_pipeline import AdvancedRAGPipeline")
    print("   pipeline = AdvancedRAGPipeline()")
    print("   result = pipeline.query('Your question here')\n")
    
    print("Option 3 - Read the guide:")
    print("   Open README.md for complete documentation\n")
    
    print("Option 4 - Explore the modules:")
    print("   rag_pipeline.py - Main RAG pipeline")
    print("   vector_store.py - Embedding & search")
    print("   document_processor.py - Document chunking")
    print("   config.py - Configuration\n")
    
    print("=" * 70)

if __name__ == "__main__":
    main()
