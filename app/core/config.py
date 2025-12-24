"""Configuration management using pydantic-settings."""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # LLM Provider Configuration
    llm_provider: str = Field(default="openai", alias="LLM_PROVIDER")  # "openai" or "huggingface"
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4-turbo-preview", alias="OPENAI_MODEL")
    openai_embedding_model: str = Field(default="text-embedding-3-small", alias="OPENAI_EMBEDDING_MODEL")
    
    # Hugging Face Configuration
    huggingface_api_key: Optional[str] = Field(default=None, alias="HUGGINGFACE_API_KEY")
    huggingface_model: str = Field(default="mistralai/Mistral-7B-Instruct-v0.2", alias="HUGGINGFACE_MODEL")
    
    # Embedding Configuration
    use_local_embeddings: bool = Field(default=False, alias="USE_LOCAL_EMBEDDINGS")
    local_embedding_model: str = Field(default="all-MiniLM-L6-v2", alias="LOCAL_EMBEDDING_MODEL")
    
    # Vector Store Configuration
    vector_store_type: str = Field(default="faiss", alias="VECTOR_STORE_TYPE")
    faiss_index_path: str = Field(default="./data/faiss_index", alias="FAISS_INDEX_PATH")
    chromadb_path: str = Field(default="./data/chromadb", alias="CHROMADB_PATH")
    
    # Document Storage
    upload_dir: str = Field(default="./data/uploads", alias="UPLOAD_DIR")
    max_file_size_mb: int = Field(default=50, alias="MAX_FILE_SIZE_MB")
    
    # Chunking Configuration
    chunk_size: int = Field(default=1000, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=200, alias="CHUNK_OVERLAP")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    debug_mode: bool = Field(default=True, alias="DEBUG_MODE")
    
    # OCR Configuration
    tesseract_cmd: Optional[str] = Field(default=None, alias="TESSERACT_CMD")
    use_easyocr: bool = Field(default=False, alias="USE_EASYOCR")
    
    # LLM Configuration
    max_tokens: int = Field(default=2000, alias="MAX_TOKENS")
    temperature: float = Field(default=0.7, alias="TEMPERATURE")
    top_k_results: int = Field(default=5, alias="TOP_K_RESULTS")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
