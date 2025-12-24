"""Embedding service for generating text embeddings."""
import logging
from typing import List, Union
import numpy as np
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating embeddings using OpenAI or local models."""
    
    def __init__(self, api_key: str = None, model: str = "text-embedding-3-small", use_local: bool = False, local_model: str = "all-MiniLM-L6-v2"):
        self.use_local = use_local
        
        if use_local:
            # Use SentenceTransformers for local embeddings
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(local_model)
            self.dimension = self.model.get_sentence_embedding_dimension()
            logger.info(f"Initialized local embedding model: {local_model}")
        else:
            # Use OpenAI embeddings
            self.client = AsyncOpenAI(api_key=api_key)
            self.model_name = model
            # Dimension depends on model
            self.dimension = 1536 if "ada-002" in model else 1536  # text-embedding-3-small is 1536
            logger.info(f"Initialized OpenAI embedding model: {model}")
    
    async def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        embeddings = await self.embed_texts([text])
        return embeddings[0]
    
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of text strings to embed
            
        Returns:
            List of embedding vectors
        """
        if not texts:
            return []
        
        # Filter empty texts
        valid_texts = [t for t in texts if t and t.strip()]
        if not valid_texts:
            return []
        
        if self.use_local:
            return await self._embed_local(valid_texts)
        else:
            return await self._embed_openai(valid_texts)
    
    async def _embed_openai(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using OpenAI API."""
        try:
            response = await self.client.embeddings.create(
                model=self.model_name,
                input=texts
            )
            
            embeddings = [item.embedding for item in response.data]
            logger.info(f"Generated {len(embeddings)} OpenAI embeddings")
            return embeddings
        
        except Exception as e:
            logger.error(f"OpenAI embedding failed: {e}")
            raise
    
    async def _embed_local(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using local SentenceTransformer model."""
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            embeddings_list = [emb.tolist() for emb in embeddings]
            logger.info(f"Generated {len(embeddings_list)} local embeddings")
            return embeddings_list
        
        except Exception as e:
            logger.error(f"Local embedding failed: {e}")
            raise
    
    def get_dimension(self) -> int:
        """Get the dimension of the embedding vectors."""
        return self.dimension
