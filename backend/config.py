"""
Configuration management for the application.
"""
import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)


class Settings:
    """Application settings loaded from environment variables."""
    
    # API Settings
    API_TITLE: str = "HTML Search API"
    API_VERSION: str = "1.0.0"
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    
    # CORS Settings
    CORS_ORIGINS: List[str] = os.getenv(
        "CORS_ORIGINS", 
        "http://localhost:3000,http://127.0.0.1:3000"
    ).split(",")
    CORS_ALLOW_CREDENTIALS: bool = os.getenv("CORS_ALLOW_CREDENTIALS", "true").lower() == "true"
    
    # Pinecone Settings
    PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
    PINECONE_INDEX_NAME: str = os.getenv("PINECONE_INDEX_NAME", "html-chunks")
    PINECONE_DIMENSION: int = int(os.getenv("PINECONE_DIMENSION", "384"))
    PINECONE_CLOUD: str = os.getenv("PINECONE_CLOUD", "aws")
    PINECONE_REGION: str = os.getenv("PINECONE_REGION", "us-east-1")
    
    # HTML Processing Settings
    MAX_TOKENS_PER_CHUNK: int = int(os.getenv("MAX_TOKENS_PER_CHUNK", "500"))
    TOKENIZER_MODEL: str = os.getenv("TOKENIZER_MODEL", "gpt2")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    
    # Search Settings
    DEFAULT_TOP_K: int = int(os.getenv("DEFAULT_TOP_K", "10"))
    DEFAULT_MIN_SCORE: float = float(os.getenv("DEFAULT_MIN_SCORE", "0.2"))  # Lowered for better results
    MAX_TOP_K: int = int(os.getenv("MAX_TOP_K", "50"))
    
    # HTTP Client Settings
    HTTP_TIMEOUT: int = int(os.getenv("HTTP_TIMEOUT", "30"))
    HTTP_MAX_SIZE: int = int(os.getenv("HTTP_MAX_SIZE", "10485760"))  # 10MB
    
    # Vector Store Settings
    BATCH_SIZE: int = int(os.getenv("BATCH_SIZE", "100"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    @classmethod
    def validate(cls) -> None:
        """Validate required settings."""
        if not cls.PINECONE_API_KEY:
            raise ValueError("PINECONE_API_KEY is required")
    
    @classmethod
    def is_production(cls) -> bool:
        """Check if running in production."""
        return cls.ENVIRONMENT.lower() == "production"


# Global settings instance
settings = Settings()

