"""
Vector store module for Pinecone integration.
"""
import uuid
from typing import List, Dict, Any
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from logger_config import logger
from config import settings
from exceptions import VectorStoreError


class VectorStore:
    """Manages vector storage and operations with Pinecone."""
    
    def __init__(self):
        """Initialize Pinecone client and embedding model."""
        if not settings.PINECONE_API_KEY:
            raise VectorStoreError("PINECONE_API_KEY not found in environment variables")
        
        logger.info("Initializing Pinecone client")
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        
        # Initialize sentence transformer for embeddings
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.embedding_dimension = settings.PINECONE_DIMENSION
    
    def _get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as list of floats
        """
        embedding = self.embedding_model.encode(text)
        return embedding.tolist()
    
    async def ensure_index_exists(self, index_name: str):
        """
        Ensure index exists, create if it doesn't.
        
        Args:
            index_name: Name of the index
        """
        existing_indexes = [idx.name for idx in self.pc.list_indexes()]
        
        if index_name not in existing_indexes:
            # Create index
            logger.info(f"Creating Pinecone index: {index_name}")
            self.pc.create_index(
                name=index_name,
                dimension=self.embedding_dimension,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud=settings.PINECONE_CLOUD,
                    region=settings.PINECONE_REGION
                )
            )
    
    async def index_chunks(
        self, 
        index_name: str, 
        chunks: List[Dict[str, Any]], 
        source_url: str
    ) -> List[str]:
        """
        Index chunks in Pinecone.
        
        Args:
            index_name: Name of the Pinecone index
            chunks: List of chunk dictionaries with 'chunk_id', 'content', 'token_count'
            source_url: URL where chunks came from
            
        Returns:
            List of chunk IDs that were indexed
        """
        await self.ensure_index_exists(index_name)
        
        index = self.pc.Index(index_name)
        
        vectors_to_upsert = []
        chunk_ids = []
        
        for chunk in chunks:
            # Generate embedding
            embedding = self._get_embedding(chunk["content"])
            
            # Create unique ID if not provided
            chunk_id = chunk.get("chunk_id", f"chunk_{uuid.uuid4().hex[:8]}")
            chunk_ids.append(chunk_id)
            
            # Prepare vector for upsert
            vector_data = {
                "id": chunk_id,
                "values": embedding,
                "metadata": {
                    "content": chunk["content"],
                    "token_count": chunk.get("token_count", 0),
                    "source_url": source_url,
                    "chunk_index": len(chunk_ids) - 1
                }
            }
            
            vectors_to_upsert.append(vector_data)
        
        # Upsert in batches (Pinecone recommends batches of 100)
        logger.info(f"Indexing {len(vectors_to_upsert)} chunks in batches of {settings.BATCH_SIZE}")
        for i in range(0, len(vectors_to_upsert), settings.BATCH_SIZE):
            batch = vectors_to_upsert[i:i + settings.BATCH_SIZE]
            index.upsert(vectors=batch)
            logger.debug(f"Upserted batch {i // settings.BATCH_SIZE + 1}")
        
        logger.info(f"Successfully indexed {len(chunk_ids)} chunks")
        
        return chunk_ids
    
    async def search(
        self, 
        index_name: str, 
        query_text: str, 
        top_k: int = 10,
        min_score: float = 0.4
    ) -> List[Dict[str, Any]]:
        """
        Search for similar chunks using semantic search.
        
        Args:
            index_name: Name of the Pinecone index
            query_text: Query text to search for
            top_k: Number of top results to return
            min_score: Minimum relevance score threshold (0.0 to 1.0)
            
        Returns:
            List of matching chunks with scores above the threshold
        """
        # Generate query embedding
        query_embedding = self._get_embedding(query_text)
        
        # Get index
        index = self.pc.Index(index_name)
        
        # Query Pinecone
        results = index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )
        
        # Format results and filter by minimum score
        formatted_results = []
        all_scores = []
        
        for match in results.matches:
            all_scores.append(match.score)
            # Only include results that meet the minimum relevance threshold
            if match.score >= min_score:
                formatted_results.append({
                    "chunk_id": match.id,
                    "content": match.metadata.get("content", ""),
                    "score": match.score,
                    "token_count": match.metadata.get("token_count", 0),
                    "metadata": match.metadata
                })
        
        # Log search statistics for debugging
        if all_scores:
            max_score = max(all_scores)
            min_found = min(all_scores)
            logger.info(
                f"Search for '{query_text}': Found {len(results.matches)} results, "
                f"score range: {min_found:.3f}-{max_score:.3f}, "
                f"threshold: {min_score}, "
                f"filtered results: {len(formatted_results)}"
            )
        
        return formatted_results
    
    async def get_index_stats(self, index_name: str) -> Dict[str, Any]:
        """Get statistics about an index."""
        try:
            index = self.pc.Index(index_name)
            stats = index.describe_index_stats()
            return {
                "index_name": index_name,
                "total_vectors": stats.total_vector_count,
                "dimension": stats.dimension,
                "index_fullness": stats.index_fullness
            }
        except Exception as e:
            logger.error(f"Failed to get index stats: {str(e)}")
            raise VectorStoreError(f"Failed to get index stats: {str(e)}")
    
    async def delete_index(self, index_name: str):
        """Delete an index."""
        try:
            logger.info(f"Deleting index: {index_name}")
            self.pc.delete_index(index_name)
            logger.info(f"Successfully deleted index: {index_name}")
        except Exception as e:
            logger.error(f"Failed to delete index {index_name}: {str(e)}")
            raise VectorStoreError(f"Failed to delete index: {str(e)}")

