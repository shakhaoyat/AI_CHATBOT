"""Image parser with OCR support."""
import logging
from pathlib import Path
from typing import Dict, Any
import os
from PIL import Image
import pytesseract

from .base import BaseParser

logger = logging.getLogger(__name__)


class ImageParser(BaseParser):
    """Parser for image files with OCR capabilities."""
    
    def __init__(self, tesseract_cmd: str = None, use_easyocr: bool = False):
        super().__init__()
        self.supported_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
        self.use_easyocr = use_easyocr
        
        # Configure Tesseract
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        
        # Initialize EasyOCR if requested
        self.easyocr_reader = None
        if use_easyocr:
            try:
                import easyocr
                self.easyocr_reader = easyocr.Reader(['en'])
                logger.info("EasyOCR initialized")
            except Exception as e:
                logger.warning(f"Could not initialize EasyOCR: {e}")
                self.use_easyocr = False
    
    async def parse(self, file_path: Path) -> Dict[str, Any]:
        """Parse image and extract text using OCR."""
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Parsing image: {file_path}")
        
        try:
            # Open and preprocess image
            image = Image.open(file_path)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Perform OCR
            text = await self._perform_ocr(image)
            
            # Extract metadata
            metadata = {
                "filename": file_path.name,
                "file_size": file_path.stat().st_size,
                "image_size": image.size,
                "image_mode": image.mode,
                "format": image.format,
            }
            
            return {
                "text": text,
                "metadata": metadata,
                "file_type": "image"
            }
        
        except Exception as e:
            logger.error(f"Failed to parse image: {e}")
            raise
    
    async def _perform_ocr(self, image: Image.Image) -> str:
        """Perform OCR on image using configured engine."""
        try:
            if self.use_easyocr and self.easyocr_reader:
                # Use EasyOCR
                import numpy as np
                img_array = np.array(image)
                results = self.easyocr_reader.readtext(img_array)
                text = "\n".join([result[1] for result in results])
            else:
                # Use Tesseract
                text = pytesseract.image_to_string(image)
            
            return text.strip()
        
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return ""
    
    async def parse_from_bytes(self, image_bytes: bytes) -> Dict[str, Any]:
        """Parse image from bytes (useful for base64 encoded images)."""
        import io
        
        try:
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Perform OCR
            text = await self._perform_ocr(image)
            
            metadata = {
                "image_size": image.size,
                "image_mode": image.mode,
            }
            
            return {
                "text": text,
                "metadata": metadata,
                "file_type": "image"
            }
        
        except Exception as e:
            logger.error(f"Failed to parse image from bytes: {e}")
            raise
