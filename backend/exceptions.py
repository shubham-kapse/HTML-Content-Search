"""
Custom exceptions for the application.
"""
from fastapi import HTTPException, status


class HTMLSearchException(HTTPException):
    """Base exception for HTML Search API."""
    
    def __init__(self, detail: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR):
        super().__init__(status_code=status_code, detail=detail)


class URLFetchError(HTMLSearchException):
    """Raised when URL fetching fails."""
    
    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_400_BAD_REQUEST
        )


class ProcessingError(HTMLSearchException):
    """Raised when content processing fails."""
    
    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class VectorStoreError(HTMLSearchException):
    """Raised when vector store operations fail."""
    
    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class ValidationError(HTMLSearchException):
    """Raised when input validation fails."""
    
    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )

