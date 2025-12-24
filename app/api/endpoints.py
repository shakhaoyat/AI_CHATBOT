"""FastAPI endpoints."""
import logging
import base64
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import JSONResponse

from app.api.models import (
    UploadResponse,
    QueryRequest,
    QueryResponse,
    FileListResponse,
    FileInfo,
    DeleteResponse,
    HealthResponse,
    ErrorResponse,
)
from app.services import RAGService
from app.utils import save_uploaded_file, get_file_size_mb, get_all_file_metadata, delete_file_metadata, delete_file
from app.parsers import ImageParser

logger = logging.getLogger(__name__)

router = APIRouter()


# Dependency to get RAG service (will be set in main.py)
_rag_service: Optional[RAGService] = None


def set_rag_service(rag_service: RAGService):
    """Set the RAG service instance."""
    global _rag_service
    _rag_service = rag_service


def get_rag_service() -> RAGService:
    """Get the RAG service instance."""
    if _rag_service is None:
        raise HTTPException(status_code=500, detail="RAG service not initialized")
    return _rag_service


@router.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Smart RAG API - Multi-Document Question Answering System",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "upload": "/upload",
            "query": "/query",
            "files": "/files",
            "health": "/health",
        },
    }


@router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check(rag_service: RAGService = Depends(get_rag_service)):
    """Health check endpoint with system stats."""
    stats = rag_service.vector_store.get_stats()
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        vector_store_stats=stats,
    )


@router.post("/upload", response_model=UploadResponse, tags=["Documents"])
async def upload_file(
    file: UploadFile = File(...),
    metadata: Optional[str] = Form(None),
    rag_service: RAGService = Depends(get_rag_service),
):
    """
    Upload and process a document.
    
    Supports: PDF, DOCX, TXT, CSV, XLSX, SQLite DB, Images (JPG, PNG)
    """
    try:
        # Check file size
        from app.core import settings
        
        # Read file content
        file_content = await file.read()
        file_size_mb = len(file_content) / (1024 * 1024)
        
        if file_size_mb > settings.max_file_size_mb:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max size: {settings.max_file_size_mb}MB",
            )
        
        # Save file
        file_path = await save_uploaded_file(
            file_content,
            file.filename,
            settings.upload_dir,
        )
        
        # Parse optional metadata
        custom_metadata = None
        if metadata:
            import json
            try:
                custom_metadata = json.loads(metadata)
            except json.JSONDecodeError:
                logger.warning("Invalid metadata JSON, ignoring")
        
        # Process document
        result = await rag_service.process_document(file_path, custom_metadata)
        
        return UploadResponse(**result)
    
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Upload failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")


@router.post("/query", response_model=QueryResponse, tags=["Query"])
async def query_documents(
    request: QueryRequest,
    rag_service: RAGService = Depends(get_rag_service),
):
    """
    Query the document knowledge base.
    
    Supports text questions and optional image input for OCR.
    """
    try:
        ocr_text = None
        
        # Process image if provided
        if request.image_base64:
            try:
                # Decode base64 image
                image_bytes = base64.b64decode(request.image_base64)
                
                # Perform OCR
                from app.core import settings
                image_parser = ImageParser(
                    tesseract_cmd=settings.tesseract_cmd,
                    use_easyocr=settings.use_easyocr,
                )
                ocr_result = await image_parser.parse_from_bytes(image_bytes)
                ocr_text = ocr_result.get("text", "")
                
                logger.info(f"OCR extracted {len(ocr_text)} characters")
            except Exception as e:
                logger.warning(f"OCR failed: {e}")
                # Continue without OCR text
        
        # Perform query
        result = await rag_service.query(
            question=request.question,
            file_id=request.file_id,
            top_k=request.top_k,
            ocr_text=ocr_text,
        )
        
        return QueryResponse(**result)
    
    except Exception as e:
        logger.error(f"Query failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


@router.get("/files", response_model=FileListResponse, tags=["Documents"])
async def list_files():
    """List all uploaded and processed files."""
    try:
        from app.core import settings
        metadata = await get_all_file_metadata(data_dir=Path(settings.upload_dir).parent)
        
        files = [FileInfo(**file_data) for file_data in metadata.values()]
        
        return FileListResponse(
            files=files,
            total_files=len(files),
        )
    
    except Exception as e:
        logger.error(f"Failed to list files: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/files/{file_id}", response_model=DeleteResponse, tags=["Documents"])
async def delete_file_endpoint(
    file_id: str,
    rag_service: RAGService = Depends(get_rag_service),
):
    """Delete a file and its vectors from the system."""
    try:
        from app.core import settings
        
        # Get file metadata
        from app.utils import get_file_metadata
        metadata = await get_file_metadata(file_id, data_dir=Path(settings.upload_dir).parent)
        
        if not metadata:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Delete from vector store
        await rag_service.delete_document(file_id)
        
        # Delete file from disk if it exists
        file_path = Path(metadata.get("file_path", ""))
        if file_path.exists():
            delete_file(file_path)
        
        # Delete metadata
        await delete_file_metadata(file_id, data_dir=Path(settings.upload_dir).parent)
        
        return DeleteResponse(
            file_id=file_id,
            status="success",
            message="File deleted successfully",
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete file: {e}")
        raise HTTPException(status_code=500, detail=str(e))
