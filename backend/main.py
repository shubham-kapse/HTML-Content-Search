"""
FastAPI application for HTML content search using vector database.
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, HttpUrl, field_validator
from typing import List, Optional
import logging

from config import settings
from logger_config import logger
from html_processor import HTMLProcessor
from vector_store import VectorStore
from search_service import SearchService
from exceptions import (
    HTMLSearchException,
    URLFetchError,
    ProcessingError,
    VectorStoreError,
    ValidationError
)

# Validate settings on startup
settings.validate()

# Initialize FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    docs_url="/docs" if not settings.is_production() else None,
    redoc_url="/redoc" if not settings.is_production() else None,
)

# CORS middleware - configure properly for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS if settings.is_production() else ["*"],
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)

# Global exception handler
@app.exception_handler(HTMLSearchException)
async def html_search_exception_handler(request, exc: HTMLSearchException):
    """Handle custom HTML Search exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.exception(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An internal server error occurred" if settings.is_production() else str(exc)
        }
    )

# Initialize services
logger.info("Initializing application services")
html_processor = HTMLProcessor()
vector_store = VectorStore()
search_service = SearchService(html_processor, vector_store)

class URLRequest(BaseModel):
    url: str
    
    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Validate URL format."""
        if not v or not v.strip():
            raise ValueError("URL cannot be empty")
        if not v.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return v.strip()

class SearchRequest(BaseModel):
    query: str
    index_name: Optional[str] = settings.PINECONE_INDEX_NAME
    min_score: Optional[float] = settings.DEFAULT_MIN_SCORE
    top_k: Optional[int] = settings.DEFAULT_TOP_K
    
    @field_validator("query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        """Validate search query."""
        if not v or not v.strip():
            raise ValueError("Search query cannot be empty")
        if len(v) > 500:  # Reasonable limit
            raise ValueError("Search query is too long (max 500 characters)")
        return v.strip()
    
    @field_validator("min_score")
    @classmethod
    def validate_min_score(cls, v: float | None) -> float:
        """Validate minimum score."""
        if v is not None and (v < 0.0 or v > 1.0):
            raise ValueError("min_score must be between 0.0 and 1.0")
        return v if v is not None else settings.DEFAULT_MIN_SCORE
    
    @field_validator("top_k")
    @classmethod
    def validate_top_k(cls, v: int | None) -> int:
        """Validate top_k."""
        if v is not None and (v < 1 or v > settings.MAX_TOP_K):
            raise ValueError(f"top_k must be between 1 and {settings.MAX_TOP_K}")
        return v or settings.DEFAULT_TOP_K

class ChunkResult(BaseModel):
    chunk_id: str
    content: str
    token_count: int
    relevance_score: float
    metadata: Optional[dict] = None

class SearchResponse(BaseModel):
    query: str
    results: List[ChunkResult]
    total_chunks: int

@app.get("/")
def read_root():
    return {"message": "HTML Search API is running!"}

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check Pinecone connection
        try:
            stats = await vector_store.get_index_stats(settings.PINECONE_INDEX_NAME)
            pinecone_status = "connected"
        except Exception:
            pinecone_status = "disconnected"
        
        return {
            "status": "healthy",
            "pinecone_configured": bool(settings.PINECONE_API_KEY),
            "pinecone_status": pinecone_status,
            "version": settings.API_VERSION,
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "unhealthy", "error": str(e)}
        )

@app.post("/process-url")
async def process_url(request: URLRequest):
    """
    Fetch HTML from URL, process it, chunk it, and index it in Pinecone.
    Returns the number of chunks created.
    """
    logger.info(f"Processing URL: {request.url}")
    
    try:
        # Fetch and parse HTML
        html_content = await html_processor.fetch_html(request.url)
        text_content = html_processor.parse_html(html_content)
        
        if not text_content or len(text_content.strip()) < 10:
            raise ValidationError("URL content is too short or empty after processing")
        
        # Tokenize and chunk
        chunks = html_processor.chunk_content(text_content)
        
        if not chunks:
            raise ProcessingError("No chunks were created from the URL content")
        
        # Index chunks in vector database
        index_name = settings.PINECONE_INDEX_NAME
        chunk_ids = await vector_store.index_chunks(index_name, chunks, request.url)
        
        logger.info(f"Successfully processed {len(chunks)} chunks from {request.url}")
        
        return {
            "url": request.url,
            "chunks_created": len(chunks),
            "chunk_ids": chunk_ids[:10],  # Return first 10 IDs for reference
            "index_name": index_name,
            "message": "URL processed and indexed successfully"
        }
    except (URLFetchError, ValidationError, ProcessingError) as e:
        logger.error(f"Error processing URL {request.url}: {str(e)}")
        raise
    except Exception as e:
        logger.exception(f"Unexpected error processing URL {request.url}: {str(e)}")
        raise ProcessingError(f"Failed to process URL: {str(e)}")

@app.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """
    Search for query across indexed HTML chunks.
    Returns top K most relevant chunks above the minimum score threshold.
    """
    logger.info(f"Searching for query: '{request.query}' (top_k={request.top_k}, min_score={request.min_score})")
    
    try:
        # Get raw results first to check scores
        raw_results = await vector_store.search(
            index_name=request.index_name or settings.PINECONE_INDEX_NAME,
            query_text=request.query,
            top_k=request.top_k,
            min_score=0.0  # Get all results first to see scores
        )
        
        # Filter by min_score
        filtered_results = [
            r for r in raw_results 
            if r["score"] >= request.min_score
        ]
        
        # Log information about scores
        if raw_results and not filtered_results:
            max_score = max(r["score"] for r in raw_results)
            logger.warning(
                f"No results above threshold {request.min_score} for '{request.query}'. "
                f"Highest score found: {max_score:.3f}"
            )
        
        # Convert to response model
        chunk_results = [
            ChunkResult(
                chunk_id=result["chunk_id"],
                content=result["content"],
                token_count=result.get("token_count", 0),
                relevance_score=result["score"],
                metadata=result.get("metadata", {})
            )
            for result in filtered_results
        ]
        
        logger.info(f"Found {len(chunk_results)} results for query: '{request.query}' (threshold: {request.min_score})")
        
        return SearchResponse(
            query=request.query,
            results=chunk_results,
            total_chunks=len(chunk_results)
        )
    except VectorStoreError as e:
        logger.error(f"Vector store error during search: {str(e)}")
        raise
    except Exception as e:
        logger.exception(f"Unexpected error during search: {str(e)}")
        raise VectorStoreError(f"Search failed: {str(e)}")

@app.get("/indexes/{index_name}/stats")
async def get_index_stats(index_name: str):
    """Get statistics about an index."""
    logger.info(f"Getting stats for index: {index_name}")
    try:
        stats = await vector_store.get_index_stats(index_name)
        return stats
    except VectorStoreError as e:
        logger.error(f"Error getting index stats: {str(e)}")
        raise

@app.delete("/indexes/{index_name}")
async def delete_index(index_name: str):
    """Delete an index."""
    logger.info(f"Deleting index: {index_name}")
    try:
        await vector_store.delete_index(index_name)
        return {"message": f"Index {index_name} deleted successfully"}
    except VectorStoreError as e:
        logger.error(f"Error deleting index: {str(e)}")
        raise

@app.on_event("startup")
async def startup_event():
    """Log startup information."""
    logger.info(f"Starting {settings.API_TITLE} v{settings.API_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Running on {settings.API_HOST}:{settings.API_PORT}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        log_level=settings.LOG_LEVEL.lower()
    )

