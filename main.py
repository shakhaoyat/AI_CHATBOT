"""Main FastAPI application entry point."""
import logging
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core import settings, setup_logging
from app.api import router, set_rag_service
from app.services import EmbeddingService, VectorStore, LLMService, RAGService
from app.parsers import ParserFactory
from app.utils import TextChunker

# Setup logging
setup_logging(
    log_level="INFO" if settings.debug_mode else "WARNING",
    log_file="./logs/api.log" if not settings.debug_mode else None,
)

logger = logging.getLogger(__name__)


# Global RAG service instance
rag_service_instance = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global rag_service_instance
    
    # Startup
    logger.info("Starting Smart RAG API...")
    
    # Create data directories
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.faiss_index_path).mkdir(parents=True, exist_ok=True)
    
    # Initialize services
    logger.info("Initializing services...")
    
    # Embedding service
    embedding_service = EmbeddingService(
        api_key=settings.openai_api_key if not settings.use_local_embeddings else None,
        model=settings.openai_embedding_model,
        use_local=settings.use_local_embeddings,
        local_model=settings.local_embedding_model,
    )
    
    # Vector store
    vector_store = VectorStore(
        dimension=embedding_service.get_dimension(),
        index_path=settings.faiss_index_path,
    )
    
    # LLM service
    llm_provider = settings.llm_provider.lower()
    if llm_provider == "huggingface":
        llm_api_key = settings.huggingface_api_key
        llm_model = settings.huggingface_model
    else:  # default to openai
        llm_api_key = settings.openai_api_key
        llm_model = settings.openai_model
    
    if not llm_api_key:
        raise ValueError(f"API key not configured for {llm_provider}. Check your .env file.")
    
    llm_service = LLMService(
        api_key=llm_api_key,
        model=llm_model,
        max_tokens=settings.max_tokens,
        temperature=settings.temperature,
        provider=llm_provider,
    )
    
    # Parser factory
    parser_factory = ParserFactory(
        tesseract_cmd=settings.tesseract_cmd,
        use_easyocr=settings.use_easyocr,
    )
    
    # Text chunker
    chunker = TextChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    
    # RAG service
    rag_service_instance = RAGService(
        embedding_service=embedding_service,
        vector_store=vector_store,
        llm_service=llm_service,
        parser_factory=parser_factory,
        chunker=chunker,
    )
    
    # Set RAG service for endpoints
    set_rag_service(rag_service_instance)
    
    logger.info("Services initialized successfully")
    logger.info(f"API server starting on {settings.api_host}:{settings.api_port}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Smart RAG API...")
    
    # Save vector store
    if rag_service_instance:
        rag_service_instance.vector_store.save()
        logger.info("Vector store saved")


# Create FastAPI app
app = FastAPI(
    title="Smart RAG API",
    description="Multi-Document Question Answering System with RAG",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include router
app.include_router(router)


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug_mode,
    )
