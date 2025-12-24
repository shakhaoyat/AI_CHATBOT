"""Vector store for storing and retrieving embeddings."""
import logging
import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import faiss

logger = logging.getLogger(__name__)


class VectorStore:
    """FAISS-based vector store for embeddings and similarity search."""
    
    def __init__(self, dimension: int, index_path: str = "./data/faiss_index"):
        self.dimension = dimension
        self.index_path = Path(index_path)
        self.index_path.mkdir(parents=True, exist_ok=True)
        
        self.index_file = self.index_path / "index.faiss"
        self.metadata_file = self.index_path / "metadata.pkl"
        
        # Initialize or load FAISS index
        self.index = None
        self.metadata = []  # List of metadata dicts corresponding to each vector
        self.load_or_create_index()
    
    def load_or_create_index(self):
        """Load existing index or create new one."""
        if self.index_file.exists():
            try:
                self.index = faiss.read_index(str(self.index_file))
                
                if self.metadata_file.exists():
                    with open(self.metadata_file, 'rb') as f:
                        self.metadata = pickle.load(f)
                
                logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors")
                return
            except Exception as e:
                logger.warning(f"Could not load index: {e}. Creating new index.")
        
        # Create new index
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
        logger.info(f"Created new FAISS index with dimension {self.dimension}")
    
    def add_vectors(self, vectors: List[List[float]], metadata_list: List[Dict[str, Any]]):
        """
        Add vectors to the index with associated metadata.
        
        Args:
            vectors: List of embedding vectors
            metadata_list: List of metadata dicts (same length as vectors)
        """
        if not vectors or not metadata_list:
            return
        
        if len(vectors) != len(metadata_list):
            raise ValueError("Number of vectors and metadata items must match")
        
        # Convert to numpy array
        vectors_array = np.array(vectors, dtype=np.float32)
        
        # Add to FAISS index
        self.index.add(vectors_array)
        
        # Store metadata
        self.metadata.extend(metadata_list)
        
        logger.info(f"Added {len(vectors)} vectors to index. Total: {self.index.ntotal}")
    
    def search(self, query_vector: List[float], top_k: int = 5, filter_file_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Search for similar vectors.
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            filter_file_id: Optional file_id to filter results
            
        Returns:
            List of results with metadata and similarity scores
        """
        if self.index.ntotal == 0:
            logger.warning("Index is empty")
            return []
        
        # Convert query to numpy array
        query_array = np.array([query_vector], dtype=np.float32)
        
        # Search - retrieve more if filtering
        search_k = top_k * 3 if filter_file_id else top_k
        distances, indices = self.index.search(query_array, search_k)
        
        # Prepare results
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx >= len(self.metadata):
                continue
            
            metadata = self.metadata[idx]
            
            # Filter by file_id if specified
            if filter_file_id and metadata.get('file_id') != filter_file_id:
                continue
            
            # Convert L2 distance to similarity score (0-1, higher is better)
            # Using exponential decay
            score = np.exp(-dist)
            
            result = {
                "text": metadata.get("text", ""),
                "score": float(score),
                "distance": float(dist),
                "metadata": metadata
            }
            results.append(result)
            
            if len(results) >= top_k:
                break
        
        logger.info(f"Found {len(results)} similar vectors")
        return results
    
    def delete_by_file_id(self, file_id: str):
        """
        Delete all vectors associated with a file_id.
        
        Note: FAISS doesn't support efficient deletion, so we rebuild the index.
        """
        # Find indices to keep
        indices_to_keep = []
        metadata_to_keep = []
        
        for idx, meta in enumerate(self.metadata):
            if meta.get('file_id') != file_id:
                indices_to_keep.append(idx)
                metadata_to_keep.append(meta)
        
        if len(indices_to_keep) == len(self.metadata):
            logger.info(f"No vectors found for file_id: {file_id}")
            return
        
        # Reconstruct vectors for kept indices
        vectors_to_keep = []
        for idx in indices_to_keep:
            vector = self.index.reconstruct(int(idx))
            vectors_to_keep.append(vector)
        
        # Create new index
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
        
        # Re-add kept vectors
        if vectors_to_keep:
            vectors_array = np.array(vectors_to_keep, dtype=np.float32)
            self.index.add(vectors_array)
            self.metadata = metadata_to_keep
        
        logger.info(f"Deleted vectors for file_id: {file_id}. Remaining: {self.index.ntotal}")
    
    def save(self):
        """Save index and metadata to disk."""
        try:
            faiss.write_index(self.index, str(self.index_file))
            
            with open(self.metadata_file, 'wb') as f:
                pickle.dump(self.metadata, f)
            
            logger.info(f"Saved FAISS index with {self.index.ntotal} vectors")
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
            raise
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector store."""
        file_ids = set()
        for meta in self.metadata:
            if 'file_id' in meta:
                file_ids.add(meta['file_id'])
        
        return {
            "total_vectors": self.index.ntotal,
            "dimension": self.dimension,
            "unique_files": len(file_ids),
        }
