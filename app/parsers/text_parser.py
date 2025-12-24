"""Text file parser."""
import logging
from pathlib import Path
from typing import Dict, Any

from .base import BaseParser

logger = logging.getLogger(__name__)


class TextParser(BaseParser):
    """Parser for plain text files."""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.txt', '.md', '.log', '.json', '.xml', '.html', '.py', '.js', '.java', '.cpp', '.c', '.h']
    
    async def parse(self, file_path: Path) -> Dict[str, Any]:
        """Parse text file and extract content."""
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Parsing text file: {file_path}")
        
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252']
            text = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        text = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if text is None:
                raise ValueError("Could not decode file with any supported encoding")
            
            metadata = {
                "filename": file_path.name,
                "file_size": file_path.stat().st_size,
                "line_count": len(text.splitlines()),
                "char_count": len(text),
            }
            
            return {
                "text": text,
                "metadata": metadata,
                "file_type": "text"
            }
        
        except Exception as e:
            logger.error(f"Failed to parse text file: {e}")
            raise
