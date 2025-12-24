"""Base parser interface for document processing."""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from pathlib import Path


class BaseParser(ABC):
    """Abstract base class for document parsers."""
    
    def __init__(self):
        self.supported_extensions: List[str] = []
    
    @abstractmethod
    async def parse(self, file_path: Path) -> Dict[str, Any]:
        """
        Parse a document and extract content.
        
        Args:
            file_path: Path to the document
            
        Returns:
            Dictionary containing:
                - text: Extracted text content
                - metadata: Additional information (pages, tables, etc.)
                - file_type: Type of document
        """
        pass
    
    def supports(self, file_extension: str) -> bool:
        """Check if parser supports the file extension."""
        return file_extension.lower() in self.supported_extensions
    
    def validate_file(self, file_path: Path) -> bool:
        """Validate if file exists and is readable."""
        return file_path.exists() and file_path.is_file()
