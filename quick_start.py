"""Quick start script to test the API with sample files."""
import asyncio
import base64
import json
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core import settings, setup_logging
from app.services import EmbeddingService, VectorStore, LLMService, RAGService
from app.parsers import ParserFactory
from app.utils import TextChunker

# Setup logging
setup_logging(log_level="INFO")


async def main():
    """Run a quick test of the RAG system."""
    print("=" * 60)
    print("Smart RAG System - Quick Start Test")
    print("=" * 60)
    
    # Check if OpenAI API key is set
    if not settings.openai_api_key or settings.openai_api_key == "your_openai_api_key_here":
        print("\n❌ Error: OPENAI_API_KEY not set in .env file")
        print("Please copy .env.example to .env and add your OpenAI API key")
        return
    
    print("\n✅ OpenAI API key found")
    
    # Initialize services
    print("\n📦 Initializing services...")
    
    embedding_service = EmbeddingService(
        api_key=settings.openai_api_key,
        model=settings.openai_embedding_model,
        use_local=settings.use_local_embeddings,
    )
    
    vector_store = VectorStore(
        dimension=embedding_service.get_dimension(),
        index_path=settings.faiss_index_path,
    )
    
    llm_service = LLMService(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
    )
    
    parser_factory = ParserFactory(
        tesseract_cmd=settings.tesseract_cmd,
        use_easyocr=settings.use_easyocr,
    )
    
    chunker = TextChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    
    rag_service = RAGService(
        embedding_service=embedding_service,
        vector_store=vector_store,
        llm_service=llm_service,
        parser_factory=parser_factory,
        chunker=chunker,
    )
    
    print("✅ Services initialized")
    
    # Create a sample document
    print("\n📝 Creating sample document...")
    sample_dir = Path("./sample_docs")
    sample_dir.mkdir(exist_ok=True)
    
    sample_file = sample_dir / "sample.txt"
    sample_content = """
    Company: TechCorp Inc.
    Invoice Number: INV-2024-001
    Date: January 15, 2024
    
    Payment Terms: Net 30 days from invoice date
    
    Items:
    1. Software License - $5,000
    2. Support Package - $2,000
    3. Training Services - $3,000
    
    Total Amount: $10,000
    
    Payment Instructions:
    - Bank Transfer to Account: 1234567890
    - Reference: INV-2024-001
    - Due Date: February 14, 2024
    """
    
    sample_file.write_text(sample_content)
    print(f"✅ Sample document created: {sample_file}")
    
    # Process document
    print("\n🔄 Processing document...")
    result = await rag_service.process_document(sample_file)
    print(f"✅ Document processed:")
    print(f"   - File ID: {result['file_id']}")
    print(f"   - Chunks: {result['chunks_created']}")
    print(f"   - Time: {result['processing_time']:.2f}s")
    
    # Query the document
    print("\n❓ Asking questions...")
    
    questions = [
        "What are the payment terms?",
        "What is the total amount?",
        "When is the payment due?",
    ]
    
    for question in questions:
        print(f"\n  Q: {question}")
        result = await rag_service.query(question, top_k=3)
        print(f"  A: {result['answer']}")
        print(f"     (Sources: {len(result['context'])}, Tokens: {result['metadata']['tokens_used']})")
    
    # Save vector store
    vector_store.save()
    
    print("\n" + "=" * 60)
    print("✅ Quick start test completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Start the API: python main.py")
    print("2. Open http://localhost:8000/docs for API documentation")
    print("3. Or start the UI: streamlit run app_ui.py")
    print("\n")


if __name__ == "__main__":
    asyncio.run(main())
