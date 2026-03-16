"""
RAG DTOs entry point.

Module này re-export tất cả DTOs từ các sub-modules:
- health: Health check response
- indexing: Indexing requests/responses
- search: Search requests/responses
- generation: Generation requests/responses
"""
from src.rag.dto.health import RagHealthResponse
from src.rag.dto.indexing import (
    IndexFromDriveRequest,
    IndexFromTextRequest,
    IndexingResponse,
)
from src.rag.dto.search import (
    SearchMode,
    SearchRequest,
    SearchResult,
    SearchResponse,
)
from src.rag.dto.generation import (
    GenerateRequest,
    Citation,
    GenerateResponse,
)


__all__ = [
    # Health
    "RagHealthResponse",
    # Indexing
    "IndexFromDriveRequest",
    "IndexFromTextRequest",
    "IndexingResponse",
    # Search
    "SearchMode",
    "SearchRequest",
    "SearchResult",
    "SearchResponse",
    # Generation
    "GenerateRequest",
    "Citation",
    "GenerateResponse",
]
