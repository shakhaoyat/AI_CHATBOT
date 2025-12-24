"""CSV and Excel file parser."""
import logging
from pathlib import Path
from typing import Dict, Any
import pandas as pd

from .base import BaseParser

logger = logging.getLogger(__name__)


class CSVParser(BaseParser):
    """Parser for CSV and Excel files."""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.csv', '.xlsx', '.xls']
    
    async def parse(self, file_path: Path) -> Dict[str, Any]:
        """Parse CSV/Excel file and convert to text representation."""
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Parsing CSV/Excel: {file_path}")
        
        try:
            # Read file based on extension
            if file_path.suffix.lower() == '.csv':
                df = pd.read_csv(file_path)
                sheets = {"Sheet1": df}
            else:
                # Read all sheets from Excel file
                sheets = pd.read_excel(file_path, sheet_name=None)
            
            # Convert each sheet to text
            text_parts = []
            total_rows = 0
            
            for sheet_name, df in sheets.items():
                if len(sheets) > 1:
                    text_parts.append(f"\n[Sheet: {sheet_name}]\n")
                
                # Basic statistics
                text_parts.append(f"Columns: {', '.join(df.columns.tolist())}")
                text_parts.append(f"Row count: {len(df)}\n")
                
                # Convert dataframe to formatted text
                # Include first few rows as sample
                text_parts.append("Sample data:")
                text_parts.append(df.head(10).to_string(index=False))
                
                # Add summary statistics for numeric columns
                numeric_cols = df.select_dtypes(include=['number']).columns
                if len(numeric_cols) > 0:
                    text_parts.append("\nSummary Statistics:")
                    text_parts.append(df[numeric_cols].describe().to_string())
                
                # Add full data (formatted)
                text_parts.append("\nFull Dataset:")
                text_parts.append(df.to_string(index=False, max_rows=1000))
                
                total_rows += len(df)
            
            full_text = "\n\n".join(text_parts)
            
            metadata = {
                "filename": file_path.name,
                "file_size": file_path.stat().st_size,
                "total_rows": total_rows,
                "sheet_count": len(sheets),
                "sheets": list(sheets.keys()),
            }
            
            return {
                "text": full_text,
                "metadata": metadata,
                "file_type": "csv" if file_path.suffix.lower() == '.csv' else "excel"
            }
        
        except Exception as e:
            logger.error(f"Failed to parse CSV/Excel: {e}")
            raise
