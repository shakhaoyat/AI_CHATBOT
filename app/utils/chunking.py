"""Text chunking utilities."""
import logging
from typing import List, Dict, Any
import tiktoken

logger = logging.getLogger(__name__)


class TextChunker:
    """Chunk text into overlapping segments for embedding."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200, encoding_name: str = "cl100k_base"):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        try:
            self.encoding = tiktoken.get_encoding(encoding_name)
        except Exception as e:
            logger.warning(f"Could not load tiktoken encoding: {e}. Using character-based chunking.")
            self.encoding = None
    
    def chunk_text(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Chunk text into overlapping segments.
        
        Args:
            text: Text to chunk
            metadata: Optional metadata to attach to each chunk
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        if not text or not text.strip():
            return []
        
        # If encoding available, use token-based chunking, else character-based
        if self.encoding:
            chunks = self._chunk_by_tokens(text)
        else:
            chunks = self._chunk_by_characters(text)
        
        # Add metadata to each chunk
        chunk_list = []
        for idx, chunk_text in enumerate(chunks):
            chunk_dict = {
                "text": chunk_text,
                "chunk_index": idx,
                "chunk_count": len(chunks),
            }
            if metadata:
                chunk_dict["metadata"] = metadata
            chunk_list.append(chunk_dict)
        
        logger.info(f"Created {len(chunk_list)} chunks from text")
        return chunk_list
    
    def _chunk_by_tokens(self, text: str) -> List[str]:
        """Chunk text by token count."""
        tokens = self.encoding.encode(text)
        chunks = []
        
        start = 0
        while start < len(tokens):
            end = start + self.chunk_size
            chunk_tokens = tokens[start:end]
            chunk_text = self.encoding.decode(chunk_tokens)
            chunks.append(chunk_text)
            start += self.chunk_size - self.chunk_overlap
        
        return chunks
    
    def _chunk_by_characters(self, text: str) -> List[str]:
        """Chunk text by character count with word boundary awareness."""
        chunks = []
        
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            
            # If not at the end, try to break at word boundary
            if end < len(text):
                # Look for last space before end
                space_idx = text.rfind(' ', start, end)
                if space_idx > start:
                    end = space_idx
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start += self.chunk_size - self.chunk_overlap
        
        return chunks
    
    def chunk_by_pages(self, text: str, page_delimiter: str = "[Page ", metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Chunk text by page markers.
        
        Useful for PDFs where we want to keep page context.
        """
        chunks = []
        pages = text.split(page_delimiter)
        
        for idx, page_text in enumerate(pages):
            if not page_text.strip():
                continue
            
            # Extract page number if present
            page_num = idx
            if ']' in page_text:
                try:
                    page_str = page_text.split(']')[0]
                    page_num = int(page_str)
                    page_text = page_text.split(']', 1)[1]
                except:
                    pass
            
            # Further chunk large pages
            if len(page_text) > self.chunk_size:
                page_chunks = self._chunk_by_characters(page_text)
                for sub_idx, chunk_text in enumerate(page_chunks):
                    chunk_dict = {
                        "text": chunk_text,
                        "page": page_num,
                        "chunk_index": sub_idx,
                    }
                    if metadata:
                        chunk_dict["metadata"] = metadata
                    chunks.append(chunk_dict)
            else:
                chunk_dict = {
                    "text": page_text.strip(),
                    "page": page_num,
                    "chunk_index": 0,
                }
                if metadata:
                    chunk_dict["metadata"] = metadata
                chunks.append(chunk_dict)
        
        return chunks
