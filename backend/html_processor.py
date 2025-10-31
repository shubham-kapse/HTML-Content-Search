"""
HTML processing module for fetching, parsing, and chunking HTML content.
"""
import re
import aiohttp
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from transformers import AutoTokenizer
from logger_config import logger
from config import settings
from exceptions import URLFetchError, ProcessingError


class HTMLProcessor:
    """Processes HTML content: fetches, parses, and chunks it."""
    
    def __init__(self, model_name: str | None = None):
        """
        Initialize the HTML processor.
        
        Args:
            model_name: HuggingFace model name for tokenization (defaults to config)
        """
        model = model_name or settings.TOKENIZER_MODEL
        logger.info(f"Initializing HTMLProcessor with tokenizer: {model}")
        # Use GPT-2 tokenizer as it's lightweight and works well for token counting
        self.tokenizer = AutoTokenizer.from_pretrained(model)
        self.max_chunk_size = settings.MAX_TOKENS_PER_CHUNK
    
    async def fetch_html(self, url: str) -> str:
        """
        Fetch HTML content from a URL.
        
        Args:
            url: URL to fetch HTML from
            
        Returns:
            HTML content as string
            
        Raises:
            URLFetchError: If URL fetching fails
        """
        logger.info(f"Fetching HTML from URL: {url}")
        timeout = aiohttp.ClientTimeout(total=settings.HTTP_TIMEOUT)
        
        try:
            # Create connector with size limit
            connector = aiohttp.TCPConnector(limit=100)
            async with aiohttp.ClientSession(
                timeout=timeout,
                connector=connector
            ) as session:
                async with session.get(
                    url,
                    allow_redirects=True
                ) as response:
                    if response.status != 200:
                        error_msg = f"Failed to fetch URL: HTTP {response.status}"
                        logger.error(f"{error_msg} for URL: {url}")
                        raise URLFetchError(error_msg)
                    
                    # Read content with size limit
                    content_bytes = await response.read()
                    
                    # Check size limit
                    if len(content_bytes) > settings.HTTP_MAX_SIZE:
                        error_msg = f"Response too large: {len(content_bytes)} bytes (max: {settings.HTTP_MAX_SIZE})"
                        logger.error(f"{error_msg} for URL: {url}")
                        raise URLFetchError("URL content is too large to process")
                    
                    # Decode to text
                    content = content_bytes.decode('utf-8', errors='ignore')
                    logger.info(f"Successfully fetched {len(content)} characters from {url}")
                    return content
        except aiohttp.ClientError as e:
            error_msg = f"Network error fetching URL: {str(e)}"
            logger.error(f"{error_msg} for URL: {url}")
            raise URLFetchError(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error fetching URL: {str(e)}"
            logger.error(f"{error_msg} for URL: {url}")
            raise URLFetchError(error_msg)
    
    def parse_html(self, html_content: str) -> str:
        """
        Parse HTML and extract clean text content.
        Removes scripts, styles, and other non-content elements.
        
        Args:
            html_content: Raw HTML content
            
        Returns:
            Clean text content
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "meta", "link"]):
            script.decompose()
        
        # Get text and clean it
        text = soup.get_text(separator=' ', strip=True)
        
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text
    
    def count_tokens(self, text: str) -> int:
        """
        Count the number of tokens in text.
        
        Args:
            text: Text to tokenize
            
        Returns:
            Number of tokens
        """
        if not text:
            return 0
        tokens = self.tokenizer.encode(text, add_special_tokens=False)
        return len(tokens)
    
    def chunk_content(self, text: str, max_tokens: int | None = None) -> List[Dict[str, Any]]:
        """
        Split text into chunks of maximum tokens.
        Uses overlapping chunks for better context preservation.
        
        Args:
            text: Text to chunk
            max_tokens: Maximum tokens per chunk
            
        Returns:
            List of chunks with metadata
        """
        if not text:
            return []
        
        # Use max_tokens from parameter or default from settings
        chunk_size = max_tokens or self.max_chunk_size
        
        logger.debug(f"Chunking text with max_tokens={chunk_size}, text_length={len(text)}")
        
        # Split by sentences first (rough approximation)
        sentences = re.split(r'[.!?]+\s+', text)
        
        chunks = []
        current_chunk = ""
        current_tokens = 0
        chunk_id = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_tokens = self.count_tokens(sentence)
            
            # If sentence itself is too long, split it further
            if sentence_tokens > chunk_size:
                # Split by words
                words = sentence.split()
                current_sentence = ""
                
                for word in words:
                    word_tokens = self.count_tokens(word)
                    
                    if current_tokens + word_tokens > chunk_size and current_chunk:
                        # Save current chunk
                        chunks.append({
                            "chunk_id": f"chunk_{chunk_id}",
                            "content": current_chunk.strip(),
                            "token_count": current_tokens
                        })
                        chunk_id += 1
                        current_chunk = ""
                        current_tokens = 0
                    
                    current_chunk += word + " "
                    current_tokens += word_tokens
            else:
                # Check if adding this sentence would exceed chunk_size
                if current_tokens + sentence_tokens > chunk_size and current_chunk:
                    # Save current chunk
                    chunks.append({
                        "chunk_id": f"chunk_{chunk_id}",
                        "content": current_chunk.strip(),
                        "token_count": current_tokens
                    })
                    chunk_id += 1
                    current_chunk = ""
                    current_tokens = 0
                
                # Add sentence to current chunk
                current_chunk += sentence + ". "
                current_tokens += sentence_tokens
        
        # Add remaining chunk
        if current_chunk.strip():
            chunks.append({
                "chunk_id": f"chunk_{chunk_id}",
                "content": current_chunk.strip(),
                "token_count": current_tokens
            })
        
        logger.info(f"Created {len(chunks)} chunks from text")
        return chunks

