"""
Router xử lý RAG health check endpoint.

Module này định nghĩa endpoint kiểm tra trạng thái các services:
- Elasticsearch connection
- LLM service availability
- Cache statistics
"""
import logging

from fastapi import APIRouter

from src.base.dependency_injection import Injects

from src.rag.doc import Tags
from src.rag.dto.main import RagHealthResponse
from src.rag.core.retrieval.cached_retriever import CachedRetriever
from src.rag.core.generation.llm_client import LLMClient
from src.rag.core.indexing.elastic_client import ElasticsearchClient


logger = logging.getLogger("app")

router = APIRouter(tags=[Tags.RAG_SEARCH])


@router.get(
    "/health",
    response_model=RagHealthResponse,
    summary="RAG service health check",
)
async def rag_health(
    es_client: ElasticsearchClient = Injects("es_client"),
    llm_client: LLMClient = Injects("llm_client"),
    retriever: CachedRetriever = Injects("retriever"),
) -> RagHealthResponse:
    """
    Kiểm tra trạng thái RAG services.

    Args:
        es_client (ElasticsearchClient): Elasticsearch client.
        llm_client (LLMClient): LLM client.
        retriever (CachedRetriever): Cached retriever.

    Returns:
        RagHealthResponse: Trạng thái các services.
    """
    es_status = "healthy" if es_client.client.ping() else "unhealthy"
    llm_status = "healthy" if llm_client.is_available() else "unhealthy"
    cache_stats = retriever.get_cache_stats()

    return RagHealthResponse(
        elasticsearch=es_status,
        llm_service=llm_status,
        index_name="rag_documents",
        cache_size=cache_stats["cache_size"],
    )
