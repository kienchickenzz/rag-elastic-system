"""
Router xử lý RAG search và generation endpoints.

Module này định nghĩa các endpoints cho:
- Hybrid search với multiple modes (BM25, dense, ELSER, hybrid)
- Answer generation với LLM và citations
- Cache management
"""
import logging

from fastapi import APIRouter

from src.base.dependency_injection import Injects

from src.rag.doc import Tags
from src.rag.dto.main import (
    SearchRequest,
    SearchResponse,
    SearchResult,
    GenerateRequest,
    GenerateResponse,
    Citation,
)
from src.rag.exception.main import (
    LLMServiceUnavailableError,
    ContentBlockedError,
)
from src.rag.core.retrieval.cached_retriever import CachedRetriever
from src.rag.core.generation.generator import AnswerGenerator
from src.rag.core.generation.llm_client import LLMClient


logger = logging.getLogger("app")

router = APIRouter(tags=[Tags.RAG_SEARCH])


# ----------
# SEARCH ENDPOINTS
# ----------

@router.post(
    "/search",
    response_model=SearchResponse,
    summary="Hybrid search documents",
)
async def search_documents(
    request: SearchRequest,
    retriever: CachedRetriever = Injects("retriever"),
) -> SearchResponse:
    """
    Tìm kiếm documents với hybrid search.

    Hỗ trợ các mode:
    - bm25_only: BM25 lexical search
    - dense_only: Dense embedding similarity
    - elser_only: ELSER sparse vectors
    - dense_bm25: Dense + BM25 với RRF fusion
    - full_hybrid: Cả 3 methods với RRF fusion

    Args:
        request (SearchRequest): Query, top_k, và mode.
        retriever (CachedRetriever): Retriever service đã inject.

    Returns:
        SearchResponse: Kết quả search.
    """
    logger.info(f"Searching: '{request.query[:50]}...' mode={request.mode}")

    results = retriever.retrieve(
        query=request.query,
        top_k=request.top_k,
        mode=request.mode,
    )

    search_results = [
        SearchResult(
            content=r["content"][:500],
            filename=r["filename"],
            chunk_id=str(r.get("chunk_id", "N/A")),
            file_url=r.get("file_url", "N/A"),
            score=round(r.get("_score", 0.0), 4),
            rank=r.get("rank", i + 1),
            search_type=r.get("search_type", request.mode),
        )
        for i, r in enumerate(results)
    ]

    return SearchResponse(
        results=search_results,
        query=request.query,
        mode=request.mode,
        total_results=len(search_results),
    )


# ----------
# GENERATION ENDPOINTS
# ----------

@router.post(
    "/generate",
    response_model=GenerateResponse,
    tags=[Tags.RAG_GENERATION],
    summary="Generate answer with citations",
    responses={
        **ContentBlockedError.get_description(),
        **LLMServiceUnavailableError.get_description(),
    },
)
async def generate_answer(
    request: GenerateRequest,
    retriever: CachedRetriever = Injects("retriever"),
    generator: AnswerGenerator = Injects("generator"),
    llm_client: LLMClient = Injects("llm_client"),
) -> GenerateResponse:
    """
    Generate câu trả lời dựa trên retrieved contexts.

    Flow:
    1. Retrieve relevant documents
    2. Check content safety (guardrails)
    3. Generate answer với LLM
    4. Format citations

    Args:
        request (GenerateRequest): Query và retrieval params.
        retriever (CachedRetriever): Retriever service.
        generator (AnswerGenerator): Generator service.
        llm_client (LLMClient): LLM client để check availability.

    Returns:
        GenerateResponse: Answer với citations.

    Raises:
        LLMServiceUnavailableError: Khi LLM service không available.
        ContentBlockedError: Khi query bị block bởi guardrails.
    """
    # Check LLM availability
    if not llm_client.is_available():
        raise LLMServiceUnavailableError(
            detail="LLM service is not available",
            service_url=llm_client.base_url,
        )

    logger.info(f"Generating answer for: '{request.query[:50]}...'")

    # Retrieve contexts
    contexts = retriever.retrieve(
        query=request.query,
        top_k=request.top_k,
        mode=request.mode,
    )

    # Generate answer
    result = generator.generate_with_citations(
        query=request.query,
        contexts=contexts,
    )

    # Check if blocked
    if result.get("status") == "content_blocked":
        raise ContentBlockedError(
            detail="Content blocked for safety reasons",
            reason=result.get("reason", ""),
        )

    # Format citations
    citations = [
        Citation(
            source_id=c["source_id"],
            filename=c["filename"],
            chunk_id=str(c.get("chunk_id", "N/A")),
            content_excerpt=c["content_excerpt"],
            score=c["score"],
            file_url=c.get("file_url", "N/A"),
        )
        for c in result.get("citations", [])
    ]

    return GenerateResponse(
        answer=result["answer"],
        citations=citations,
        status=result["status"],
        model_used=result["model_used"],
        query=request.query,
    )


# ----------
# CACHE MANAGEMENT
# ----------

@router.post(
    "/cache/clear",
    summary="Clear retrieval cache",
)
async def clear_cache(
    retriever: CachedRetriever = Injects("retriever"),
) -> dict:
    """
    Xóa cache của retriever.

    Args:
        retriever (CachedRetriever): Cached retriever.

    Returns:
        dict: Confirmation message.
    """
    retriever.clear_cache()
    return {"message": "Cache cleared successfully"}
