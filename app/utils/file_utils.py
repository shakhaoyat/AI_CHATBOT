"""File utility functions."""
import hashlib
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
import aiofiles
import shutil

logger = logging.getLogger(__name__)


def generate_file_id(file_path: Path) -> str:
    """Generate unique ID for a file based on content hash."""
    hasher = hashlib.sha256()
    
    with open(file_path, 'rb') as f:
        while chunk := f.read(8192):
            hasher.update(chunk)
    
    return hasher.hexdigest()[:16]


async def save_uploaded_file(file_content: bytes, filename: str, upload_dir: str) -> Path:
    """Save uploaded file to disk."""
    upload_path = Path(upload_dir)
    upload_path.mkdir(parents=True, exist_ok=True)
    
    file_path = upload_path / filename
    
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(file_content)
    
    logger.info(f"Saved file: {file_path}")
    return file_path


def get_file_metadata_path(data_dir: str = "./data") -> Path:
    """Get path to metadata file."""
    metadata_path = Path(data_dir) / "metadata.json"
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    return metadata_path


async def save_file_metadata(file_id: str, metadata: Dict[str, Any], data_dir: str = "./data"):
    """Save metadata for a processed file."""
    metadata_path = get_file_metadata_path(data_dir)
    
    # Load existing metadata
    if metadata_path.exists():
        async with aiofiles.open(metadata_path, 'r') as f:
            content = await f.read()
            all_metadata = json.loads(content)
    else:
        all_metadata = {}
    
    # Add/update metadata
    all_metadata[file_id] = metadata
    
    # Save back
    async with aiofiles.open(metadata_path, 'w') as f:
        await f.write(json.dumps(all_metadata, indent=2))
    
    logger.info(f"Saved metadata for file_id: {file_id}")


async def get_file_metadata(file_id: str, data_dir: str = "./data") -> Optional[Dict[str, Any]]:
    """Get metadata for a specific file."""
    metadata_path = get_file_metadata_path(data_dir)
    
    if not metadata_path.exists():
        return None
    
    async with aiofiles.open(metadata_path, 'r') as f:
        content = await f.read()
        all_metadata = json.loads(content)
    
    return all_metadata.get(file_id)


async def get_all_file_metadata(data_dir: str = "./data") -> Dict[str, Any]:
    """Get metadata for all files."""
    metadata_path = get_file_metadata_path(data_dir)
    
    if not metadata_path.exists():
        return {}
    
    async with aiofiles.open(metadata_path, 'r') as f:
        content = await f.read()
        return json.loads(content)


async def delete_file_metadata(file_id: str, data_dir: str = "./data"):
    """Delete metadata for a specific file."""
    metadata_path = get_file_metadata_path(data_dir)
    
    if not metadata_path.exists():
        return
    
    async with aiofiles.open(metadata_path, 'r') as f:
        content = await f.read()
        all_metadata = json.loads(content)
    
    if file_id in all_metadata:
        del all_metadata[file_id]
        
        async with aiofiles.open(metadata_path, 'w') as f:
            await f.write(json.dumps(all_metadata, indent=2))
        
        logger.info(f"Deleted metadata for file_id: {file_id}")


def delete_file(file_path: Path):
    """Delete a file from disk."""
    if file_path.exists():
        file_path.unlink()
        logger.info(f"Deleted file: {file_path}")


def clean_directory(directory: Path, keep_hidden: bool = True):
    """Clean all files in a directory."""
    if not directory.exists():
        return
    
    for item in directory.iterdir():
        if keep_hidden and item.name.startswith('.'):
            continue
        
        if item.is_file():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)
    
    logger.info(f"Cleaned directory: {directory}")


def get_file_size_mb(file_path: Path) -> float:
    """Get file size in MB."""
    size_bytes = file_path.stat().st_size
    return size_bytes / (1024 * 1024)
