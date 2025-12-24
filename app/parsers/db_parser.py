"""SQLite database parser."""
import logging
from pathlib import Path
from typing import Dict, Any, List
import sqlite3
import pandas as pd

from .base import BaseParser

logger = logging.getLogger(__name__)


class DatabaseParser(BaseParser):
    """Parser for SQLite databases."""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.db', '.sqlite', '.sqlite3']
    
    async def parse(self, file_path: Path) -> Dict[str, Any]:
        """Parse SQLite database and extract schema + sample data."""
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Parsing database: {file_path}")
        
        try:
            conn = sqlite3.connect(file_path)
            
            # Get list of tables
            tables = self._get_tables(conn)
            
            text_parts = []
            text_parts.append(f"Database: {file_path.name}")
            text_parts.append(f"Tables: {', '.join(tables)}\n")
            
            # Extract schema and sample data from each table
            for table in tables:
                text_parts.append(f"\n{'='*50}")
                text_parts.append(f"Table: {table}")
                text_parts.append(f"{'='*50}\n")
                
                # Get schema
                schema = self._get_table_schema(conn, table)
                text_parts.append("Schema:")
                text_parts.append(schema)
                
                # Get sample data
                try:
                    df = pd.read_sql_query(f"SELECT * FROM {table} LIMIT 100", conn)
                    
                    text_parts.append(f"\nRow count: {len(df)}")
                    text_parts.append(f"Columns: {', '.join(df.columns.tolist())}\n")
                    
                    if len(df) > 0:
                        text_parts.append("Sample data (first 10 rows):")
                        text_parts.append(df.head(10).to_string(index=False))
                        
                        # Add summary statistics for numeric columns
                        numeric_cols = df.select_dtypes(include=['number']).columns
                        if len(numeric_cols) > 0:
                            text_parts.append("\nSummary Statistics:")
                            text_parts.append(df[numeric_cols].describe().to_string())
                except Exception as e:
                    logger.warning(f"Could not read data from table {table}: {e}")
                    text_parts.append(f"Could not read data: {e}")
            
            conn.close()
            
            full_text = "\n\n".join(text_parts)
            
            metadata = {
                "filename": file_path.name,
                "file_size": file_path.stat().st_size,
                "table_count": len(tables),
                "tables": tables,
            }
            
            return {
                "text": full_text,
                "metadata": metadata,
                "file_type": "database"
            }
        
        except Exception as e:
            logger.error(f"Failed to parse database: {e}")
            raise
    
    def _get_tables(self, conn: sqlite3.Connection) -> List[str]:
        """Get list of tables in the database."""
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        return tables
    
    def _get_table_schema(self, conn: sqlite3.Connection, table_name: str) -> str:
        """Get the CREATE TABLE statement for a table."""
        cursor = conn.cursor()
        cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
        result = cursor.fetchone()
        return result[0] if result else "No schema found"
