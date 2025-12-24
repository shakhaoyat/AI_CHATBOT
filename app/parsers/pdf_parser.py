"""PDF document parser supporting both text extraction and OCR."""
import logging
from pathlib import Path
from typing import Dict, Any, List
import fitz  # PyMuPDF
import pdfplumber
from PIL import Image
import io

from .base import BaseParser

logger = logging.getLogger(__name__)


class PDFParser(BaseParser):
    """Parser for PDF documents with OCR support for scanned PDFs."""
    
    def __init__(self, use_ocr: bool = True):
        super().__init__()
        self.supported_extensions = ['.pdf']
        self.use_ocr = use_ocr
    
    async def parse(self, file_path: Path) -> Dict[str, Any]:
        """
        Parse PDF document and extract text content.
        
        Tries text extraction first, falls back to OCR if needed.
        """
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Parsing PDF: {file_path}")
        
        # Try text extraction first with PyMuPDF
        text_content = await self._extract_text_pymupdf(file_path)
        
        # If minimal text found, try OCR
        if len(text_content.strip()) < 100 and self.use_ocr:
            logger.info("Minimal text found, attempting OCR...")
            text_content = await self._extract_text_ocr(file_path)
        
        # Extract metadata
        metadata = await self._extract_metadata(file_path)
        
        return {
            "text": text_content,
            "metadata": metadata,
            "file_type": "pdf",
            "pages": metadata.get("page_count", 0)
        }
    
    async def _extract_text_pymupdf(self, file_path: Path) -> str:
        """Extract text using PyMuPDF."""
        text_parts = []
        
        try:
            doc = fitz.open(file_path)
            for page_num, page in enumerate(doc, 1):
                text = page.get_text()
                if text.strip():
                    text_parts.append(f"[Page {page_num}]\n{text}")
            doc.close()
        except Exception as e:
            logger.error(f"PyMuPDF extraction failed: {e}")
            # Fallback to pdfplumber
            return await self._extract_text_pdfplumber(file_path)
        
        return "\n\n".join(text_parts)
    
    async def _extract_text_pdfplumber(self, file_path: Path) -> str:
        """Extract text using pdfplumber (better for tables)."""
        text_parts = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        text_parts.append(f"[Page {page_num}]\n{text}")
                    
                    # Extract tables separately
                    tables = page.extract_tables()
                    for table_num, table in enumerate(tables, 1):
                        if table:
                            table_text = self._format_table(table)
                            text_parts.append(f"[Page {page_num}, Table {table_num}]\n{table_text}")
        except Exception as e:
            logger.error(f"pdfplumber extraction failed: {e}")
        
        return "\n\n".join(text_parts)
    
    async def _extract_text_ocr(self, file_path: Path) -> str:
        """Extract text using OCR for scanned PDFs."""
        from .image_parser import ImageParser
        
        text_parts = []
        
        try:
            doc = fitz.open(file_path)
            image_parser = ImageParser()
            
            for page_num, page in enumerate(doc, 1):
                # Convert page to image
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better OCR
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                
                # Perform OCR
                ocr_text = await image_parser._perform_ocr(img)
                if ocr_text.strip():
                    text_parts.append(f"[Page {page_num} - OCR]\n{ocr_text}")
            
            doc.close()
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
        
        return "\n\n".join(text_parts)
    
    async def _extract_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract PDF metadata."""
        metadata = {
            "filename": file_path.name,
            "file_size": file_path.stat().st_size,
        }
        
        try:
            doc = fitz.open(file_path)
            metadata.update({
                "page_count": len(doc),
                "title": doc.metadata.get("title", ""),
                "author": doc.metadata.get("author", ""),
                "subject": doc.metadata.get("subject", ""),
                "creator": doc.metadata.get("creator", ""),
            })
            doc.close()
        except Exception as e:
            logger.warning(f"Could not extract metadata: {e}")
        
        return metadata
    
    def _format_table(self, table: List[List[str]]) -> str:
        """Format table data as readable text."""
        if not table:
            return ""
        
        lines = []
        for row in table:
            cleaned_row = [str(cell) if cell else "" for cell in row]
            lines.append(" | ".join(cleaned_row))
        
        return "\n".join(lines)
