"""Word document (.docx) parser."""
import logging
from pathlib import Path
from typing import Dict, Any
from docx import Document

from .base import BaseParser

logger = logging.getLogger(__name__)


class DocxParser(BaseParser):
    """Parser for Microsoft Word documents."""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.docx']
    
    async def parse(self, file_path: Path) -> Dict[str, Any]:
        """Parse DOCX document and extract text content."""
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Parsing DOCX: {file_path}")
        
        try:
            doc = Document(file_path)
            
            # Extract paragraphs
            text_parts = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # Extract tables
            for table_num, table in enumerate(doc.tables, 1):
                table_text = self._extract_table(table)
                if table_text:
                    text_parts.append(f"\n[Table {table_num}]\n{table_text}")
            
            full_text = "\n\n".join(text_parts)
            
            # Extract metadata
            metadata = {
                "filename": file_path.name,
                "file_size": file_path.stat().st_size,
                "paragraph_count": len(doc.paragraphs),
                "table_count": len(doc.tables),
            }
            
            # Try to extract core properties
            try:
                core_props = doc.core_properties
                metadata.update({
                    "title": core_props.title or "",
                    "author": core_props.author or "",
                    "subject": core_props.subject or "",
                    "created": str(core_props.created) if core_props.created else "",
                    "modified": str(core_props.modified) if core_props.modified else "",
                })
            except Exception as e:
                logger.warning(f"Could not extract core properties: {e}")
            
            return {
                "text": full_text,
                "metadata": metadata,
                "file_type": "docx"
            }
        
        except Exception as e:
            logger.error(f"Failed to parse DOCX: {e}")
            raise
    
    def _extract_table(self, table) -> str:
        """Extract text from a Word table."""
        rows = []
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            if any(cells):  # Only include non-empty rows
                rows.append(" | ".join(cells))
        return "\n".join(rows)
