"""
Simple Usage Example - Company FAQ Bot
Demonstrates the complete RAG pipeline with Groq
"""

from rag_pipeline import AdvancedRAGPipeline, print_result

def load_knowledge_base_from_file(file_path: str) -> list:
    """
    Load documents from a text file
    
    File format: Simple text that gets chunked automatically
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create a single document from the file
    # The pipeline will automatically chunk it
    return [
        {
            "content": content,
            "metadata": {"source": "Company_FAQ.txt", "type": "knowledge_base"}
        }
    ]

def main():
    """Main example"""
    print("\n" + "=" * 70)
    print("🤖 ADVANCED RAG PIPELINE - FAQ CHATBOT")
    print("=" * 70)
    
    # Initialize pipeline
    pipeline = AdvancedRAGPipeline()
    
    # Load knowledge base from file
    print("\n📂 Loading knowledge base from file...")
    try:
        documents = load_knowledge_base_from_file('./data/knowledge_base.txt')
        pipeline.load_documents(documents)
    except FileNotFoundError:
        print("⚠️  knowledge_base.txt not found. Using example documents.\n")
        
        # Fallback to inline documents
        documents = [
            {
                "content": """
                Our company provides AI and machine learning solutions. 
                We offer services including model development, consulting, and data analysis.
                Pricing starts at $999/month for subscriptions and $150/hour for consulting.
                We support Python, TensorFlow, PyTorch, and cloud platforms like AWS.
                Response time is 1 hour for critical issues and we guarantee 99.9% uptime.
                """,
                "metadata": {"source": "Company_Overview.txt"}
            },
            {
                "content": """
                Implementation typically takes 2-4 weeks including discovery, design, 
                development, testing and deployment. We provide 24/7 support including 
                email, phone during business hours, and Slack integration.
                """,
                "metadata": {"source": "Implementation_Guide.txt"}
            }
        ]
        pipeline.load_documents(documents)
    
    # Example queries
    example_queries = [
        "What services does your company provide?",
        "How long does implementation take?",
        "What is your support availability?",
        "How much does it cost?",
        "What technologies do you use?"
    ]
    
    print("\n" + "=" * 70)
    print("📝 EXAMPLE QUERIES TO PROCESS")
    print("=" * 70)
    
    for i, query in enumerate(example_queries, 1):
        print(f"\n{i}. {query}")
    
    # Process first query as example
    print("\n" + "=" * 70)
    print("🚀 PROCESSING FIRST QUERY IN DETAIL")
    print("=" * 70)
    
    result = pipeline.query(example_queries[0])
    print_result(result)
    
    # Interactive mode
    print("\n" + "=" * 70)
    print("💬 INTERACTIVE MODE - Ask your own questions")
    print("=" * 70)
    print("(Type 'quit' to exit)\n")
    
    while True:
        user_query = input("Your question: ").strip()
        
        if user_query.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        if not user_query:
            continue
        
        result = pipeline.query(user_query)
        print_result(result)

if __name__ == "__main__":
    main()
