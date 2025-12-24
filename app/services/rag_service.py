"""RAG service orchestrating document processing and querying."""
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import time

from app.parsers import ParserFactory
from app.utils import TextChunker, generate_file_id, save_file_metadata, get_file_metadata
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)


class RAGService:
    """Main service for RAG operations."""
    
    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: VectorStore,
        llm_service: LLMService,
        parser_factory: ParserFactory,
        chunker: TextChunker,
    ):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.llm_service = llm_service
        self.parser_factory = parser_factory
        self.chunker = chunker
    
    async def process_document(
        self,
        file_path: Path,
        custom_metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Process a document: parse, chunk, embed, and store.
        
        Args:
            file_path: Path to document
            custom_metadata: Optional additional metadata
            
        Returns:
            Processing result with file_id and stats
        """
        start_time = time.time()
        logger.info(f"Processing document: {file_path}")
        
        # Parse document
        parsed_data = await self.parser_factory.parse_file(file_path)
        text = parsed_data["text"]
        doc_metadata = parsed_data["metadata"]
        
        if not text or not text.strip():
            raise ValueError("No text content extracted from document")
        
        # Generate file ID
        file_id = generate_file_id(file_path)
        
        # Merge metadata
        if custom_metadata:
            doc_metadata.update(custom_metadata)
        doc_metadata["file_id"] = file_id
        doc_metadata["file_path"] = str(file_path)
        
        # Chunk text
        if "[Page " in text:
            # Use page-based chunking for documents with page markers
            chunks = self.chunker.chunk_by_pages(text, metadata=doc_metadata)
        else:
            chunks = self.chunker.chunk_text(text, metadata=doc_metadata)
        
        if not chunks:
            raise ValueError("No chunks created from document")
        
        logger.info(f"Created {len(chunks)} chunks")
        
        # Generate embeddings
        chunk_texts = [chunk["text"] for chunk in chunks]
        embeddings = await self.embedding_service.embed_texts(chunk_texts)
        
        # Prepare metadata for each chunk
        chunk_metadata_list = []
        for chunk in chunks:
            meta = {
                "file_id": file_id,
                "text": chunk["text"],
                "chunk_index": chunk.get("chunk_index", 0),
                "filename": doc_metadata.get("filename", ""),
            }
            
            # Add page info if available
            if "page" in chunk:
                meta["page"] = chunk["page"]
            
            # Add custom metadata
            if "metadata" in chunk:
                meta.update(chunk["metadata"])
            
            chunk_metadata_list.append(meta)
        
        # Store in vector database
        self.vector_store.add_vectors(embeddings, chunk_metadata_list)
        self.vector_store.save()
        
        # Save file metadata
        file_metadata = {
            "file_id": file_id,
            "filename": doc_metadata.get("filename", ""),
            "file_type": parsed_data.get("file_type", "unknown"),
            "file_size": doc_metadata.get("file_size", 0),
            "chunks_count": len(chunks),
            "processed_at": time.time(),
            "custom_metadata": custom_metadata or {},
        }
        await save_file_metadata(file_id, file_metadata)
        
        processing_time = time.time() - start_time
        
        result = {
            "file_id": file_id,
            "filename": doc_metadata.get("filename", ""),
            "file_type": parsed_data.get("file_type", "unknown"),
            "chunks_created": len(chunks),
            "processing_time": processing_time,
            "status": "success",
        }
        
        logger.info(f"Document processed successfully in {processing_time:.2f}s")
        return result
    
    async def query(
        self,
        question: str,
        file_id: Optional[str] = None,
        top_k: int = 5,
        ocr_text: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Query the RAG system.
        
        Args:
            question: User's question
            file_id: Optional file_id to limit search
            top_k: Number of relevant chunks to retrieve
            ocr_text: Optional OCR text from image
            
        Returns:
            Answer with context and sources
        """
        start_time = time.time()
        logger.info(f"Processing query: {question[:100]}...")
        
        # If OCR text provided, append to question
        if ocr_text:
            question = f"{question}\n\nImage Text (OCR):\n{ocr_text}"
        
        # Generate query embedding
        query_embedding = await self.embedding_service.embed_text(question)
        
        # Search vector store
        search_results = self.vector_store.search(
            query_vector=query_embedding,
            top_k=top_k,
            filter_file_id=file_id,
        )
        
        if not search_results:
            return {
                "answer": "I couldn't find any relevant information to answer your question.",
                "context": [],
                "metadata": {
                    "processing_time": time.time() - start_time,
                    "chunks_retrieved": 0,
                },
            }
        
        # Generate answer using LLM
        llm_result = await self.llm_service.generate_with_context(
            question=question,
            context_chunks=search_results,
        )
        
        processing_time = time.time() - start_time
        
        # Format response
        result = {
            "answer": llm_result["answer"],
            "context": [
                {
                    "text": chunk["text"][:500] + "..." if len(chunk["text"]) > 500 else chunk["text"],
                    "source": chunk["metadata"].get("filename", "Unknown"),
                    "page": chunk["metadata"].get("page") or chunk.get("page"),
                    "score": round(chunk["score"], 3),
                }
                for chunk in search_results
            ],
            "metadata": {
                "model": llm_result["model"],
                "tokens_used": llm_result["tokens_used"],
                "processing_time": round(processing_time, 2),
                "chunks_retrieved": len(search_results),
                "sources": llm_result.get("sources", []),
            },
        }
        
        logger.info(f"Query processed in {processing_time:.2f}s")
        return result
    
    async def delete_document(self, file_id: str):
        """Delete a document from the system."""
        self.vector_store.delete_by_file_id(file_id)
        self.vector_store.save()
        logger.info(f"Deleted document: {file_id}")
