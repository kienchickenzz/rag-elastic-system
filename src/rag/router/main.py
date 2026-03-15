"""
Router xử lý RAG API endpoints.

Module này định nghĩa các endpoints cho:
- Document indexing (từ Google Drive hoặc text)
- Hybrid search
- Answer generation với citations
"""
import logging

from fastapi import APIRouter

from src.base.dependency_injection import Injects

from src.rag.doc import Tags
from src.rag.dto.main import (
    IndexFromDriveRequest,
    IndexFromTextRequest,
    IndexingResponse,
    SearchRequest,
    SearchResponse,
    SearchResult,
    GenerateRequest,
    GenerateResponse,
    Citation,
    RagHealthResponse,
)
from src.rag.exception.main import (
    LLMServiceUnavailableError,
    ContentBlockedError,
)

from src.rag.core.context import PipelineContext
from src.rag.core.pipeline import Pipeline
from src.rag.core.retrieval.cached_retriever import CachedRetriever
from src.rag.core.generation.generator import AnswerGenerator
from src.rag.core.generation.llm_client import LLMClient
from src.rag.core.indexing.elastic_client import ElasticsearchClient


logger = logging.getLogger("app")

router = APIRouter(prefix="/rag", tags=[Tags.RAG_SEARCH])


# =============================================================================
# HEALTH CHECK
# =============================================================================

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


# =============================================================================
# INDEXING ENDPOINTS
# =============================================================================

@router.post(
    "/index/drive",
    response_model=IndexingResponse,
    tags=[Tags.RAG_INDEXING],
    summary="Index documents from Google Drive",
)
async def index_from_drive(
    request: IndexFromDriveRequest,
    pipeline: Pipeline = Injects("indexing_pipeline"),
) -> IndexingResponse:
    """
    Index documents từ Google Drive public folder.

    Flow: Fetch → Parse → Chunk → Index

    Args:
        request (IndexFromDriveRequest): Chứa folder_id.
        pipeline (Pipeline): Indexing pipeline đã inject.

    Returns:
        IndexingResponse: Kết quả indexing.
    """
    logger.info(f"Indexing from Google Drive folder: {request.folder_id}")

    context = PipelineContext(
        folder_id=request.folder_id,
        source_type="google_drive",
    )

    result_context = pipeline.execute(context)
    response_data = result_context.to_response()

    return IndexingResponse(**response_data)


@router.post(
    "/index/text",
    response_model=IndexingResponse,
    tags=[Tags.RAG_INDEXING],
    summary="Index text directly (for testing)",
)
async def index_from_text(
    request: IndexFromTextRequest,
    pipeline: Pipeline = Injects("indexing_pipeline"),
) -> IndexingResponse:
    """
    Index text trực tiếp (dùng cho testing/demo).

    Args:
        request (IndexFromTextRequest): Chứa text và filename.
        pipeline (Pipeline): Indexing pipeline đã inject.

    Returns:
        IndexingResponse: Kết quả indexing.
    """
    logger.info(f"Indexing sample text: {request.filename}")

    context = PipelineContext(
        sample_text=request.text,
        source_type="sample",
        metadata={"filename": request.filename},
    )

    result_context = pipeline.execute(context)
    response_data = result_context.to_response()

    return IndexingResponse(**response_data)


# =============================================================================
# SEARCH ENDPOINTS
# =============================================================================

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


# =============================================================================
# GENERATION ENDPOINTS
# =============================================================================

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


# =============================================================================
# CACHE MANAGEMENT
# =============================================================================

@router.post(
    "/cache/clear",
    summary="Clear retrieval cache",
)
async def clear_cache(
    retriever: CachedRetriever = Injects("retriever"),
) -> dict:
    """
    Xóa cache của retriever.

    Returns:
        dict: Confirmation message.
    """
    retriever.clear_cache()
    return {"message": "Cache cleared successfully"}
