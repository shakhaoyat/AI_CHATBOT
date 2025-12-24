"""Document parser factory and initialization."""
from pathlib import Path
from typing import Dict, Any, Optional

from .base import BaseParser
from .pdf_parser import PDFParser
from .docx_parser import DocxParser
from .image_parser import ImageParser
from .csv_parser import CSVParser
from .db_parser import DatabaseParser
from .text_parser import TextParser


class ParserFactory:
    """Factory class to get appropriate parser for a file."""
    
    def __init__(self, tesseract_cmd: str = None, use_easyocr: bool = False):
        self.parsers = {
            'pdf': PDFParser(use_ocr=True),
            'docx': DocxParser(),
            'image': ImageParser(tesseract_cmd=tesseract_cmd, use_easyocr=use_easyocr),
            'csv': CSVParser(),
            'database': DatabaseParser(),
            'text': TextParser(),
        }
    
    def get_parser(self, file_path: Path) -> Optional[BaseParser]:
        """Get appropriate parser for file based on extension."""
        extension = file_path.suffix.lower()
        
        for parser in self.parsers.values():
            if parser.supports(extension):
                return parser
        
        return None
    
    async def parse_file(self, file_path: Path) -> Dict[str, Any]:
        """Parse file using appropriate parser."""
        parser = self.get_parser(file_path)
        
        if parser is None:
            raise ValueError(f"Unsupported file type: {file_path.suffix}")
        
        return await parser.parse(file_path)


__all__ = [
    'BaseParser',
    'PDFParser',
    'DocxParser',
    'ImageParser',
    'CSVParser',
    'DatabaseParser',
    'TextParser',
    'ParserFactory',
]
