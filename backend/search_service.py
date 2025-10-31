"""
Search service that combines HTML processing and vector search.
"""
from typing import List, Dict, Any
from html_processor import HTMLProcessor
from vector_store import VectorStore


class SearchService:
    """Service for performing searches across indexed HTML chunks."""
    
    def __init__(self, html_processor: HTMLProcessor, vector_store: VectorStore):
        """
        Initialize search service.
        
        Args:
            html_processor: HTMLProcessor instance
            vector_store: VectorStore instance
        """
        self.html_processor = html_processor
        self.vector_store = vector_store
    
    async def search(
        self, 
        query: str, 
        index_name: str = "html-chunks", 
        top_k: int = 10,
        min_score: float = 0.4
    ) -> List[Dict[str, Any]]:
        """
        Search for query across indexed chunks.
        
        Args:
            query: Search query
            index_name: Name of the Pinecone index
            top_k: Number of top results to return
            min_score: Minimum relevance score threshold (0.0 to 1.0)
            
        Returns:
            List of matching chunks sorted by relevance (above threshold)
        """
        results = await self.vector_store.search(
            index_name=index_name,
            query_text=query,
            top_k=top_k,
            min_score=min_score
        )
        
        # Results are already sorted by relevance score from Pinecone
        return results

