"""
Module định nghĩa DTOs cho RAG API requests và responses.

Cung cấp các Pydantic models cho indexing, search, và generation endpoints.
"""
from typing import List, Optional, Literal
from pydantic import Field

from src.base.dto.main import RequestBase, ResponseBase


# =============================================================================
# INDEXING DTOs
# =============================================================================

class IndexFromDriveRequest(RequestBase):
    """
    Request để index documents từ Google Drive folder.

    Args:
        folder_id (str): Google Drive folder ID chứa PDFs.
    """

    folder_id: str = Field(
        ...,
        min_length=1,
        description="Google Drive public folder ID"
    )


class IndexFromTextRequest(RequestBase):
    """
    Request để index text trực tiếp (testing/demo).

    Args:
        text (str): Nội dung text cần index.
        filename (str): Tên file giả định.
    """

    text: str = Field(..., min_length=1, description="Text content to index")
    filename: str = Field(default="sample.txt", description="Virtual filename")


class IndexingResponse(ResponseBase):
    """
    Response sau khi indexing hoàn tất.

    Args:
        status (str): Trạng thái indexing.
        documents_processed (int): Số documents đã xử lý.
        chunks_indexed (int): Số chunks đã index.
        errors (int): Số lỗi xảy ra.
        error_messages (List[str]): Chi tiết các lỗi.
    """

    status: str
    documents_processed: int
    chunks_indexed: int
    errors: int
    error_messages: List[str] = Field(default_factory=list)
    source: str = "google_drive"


# =============================================================================
# SEARCH DTOs
# =============================================================================

SearchMode = Literal["bm25_only", "dense_only", "elser_only", "dense_bm25", "full_hybrid"]


class SearchRequest(RequestBase):
    """
    Request để search documents.

    Args:
        query (str): Câu query tìm kiếm.
        top_k (int): Số kết quả trả về (1-20).
        mode (SearchMode): Chế độ search.
    """

    query: str = Field(..., min_length=3, max_length=1000, description="Search query")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of results")
    mode: SearchMode = Field(default="dense_bm25", description="Search mode")


class SearchResult(ResponseBase):
    """
    Một kết quả search.

    Args:
        content (str): Nội dung chunk.
        filename (str): Tên file nguồn.
        chunk_id (str): ID của chunk.
        score (float): Điểm relevance.
        rank (int): Thứ hạng kết quả.
        search_type (str): Loại search đã dùng.
    """

    content: str
    filename: str
    chunk_id: str
    file_url: str = "N/A"
    score: float
    rank: int
    search_type: str


class SearchResponse(ResponseBase):
    """
    Response chứa kết quả search.

    Args:
        results (List[SearchResult]): Danh sách kết quả.
        query (str): Query đã search.
        mode (str): Mode đã sử dụng.
        total_results (int): Tổng số kết quả.
    """

    results: List[SearchResult]
    query: str
    mode: str
    total_results: int


# =============================================================================
# GENERATION DTOs
# =============================================================================

class GenerateRequest(RequestBase):
    """
    Request để generate answer.

    Args:
        query (str): Câu hỏi cần trả lời.
        top_k (int): Số documents để retrieve.
        mode (SearchMode): Chế độ retrieval.
    """

    query: str = Field(..., min_length=3, max_length=1000, description="Question to answer")
    top_k: int = Field(default=5, ge=1, le=20, description="Number of contexts")
    mode: SearchMode = Field(default="dense_bm25", description="Retrieval mode")


class Citation(ResponseBase):
    """
    Citation cho một source.

    Args:
        source_id (int): ID của source.
        filename (str): Tên file nguồn.
        content_excerpt (str): Trích đoạn nội dung.
        score (float): Điểm relevance.
        file_url (str): URL file gốc.
    """

    source_id: int
    filename: str
    chunk_id: str
    content_excerpt: str
    score: float
    file_url: str


class GenerateResponse(ResponseBase):
    """
    Response chứa câu trả lời và citations.

    Args:
        answer (str): Câu trả lời từ LLM.
        citations (List[Citation]): Danh sách citations.
        status (str): Trạng thái generation.
        model_used (str): Model LLM đã dùng.
    """

    answer: str
    citations: List[Citation] = Field(default_factory=list)
    status: str
    model_used: str
    query: Optional[str] = None


# =============================================================================
# HEALTH/STATUS DTOs
# =============================================================================

class RagHealthResponse(ResponseBase):
    """
    Response cho RAG health check.

    Args:
        elasticsearch (str): Trạng thái ES connection.
        llm_service (str): Trạng thái LLM service.
        index_name (str): Tên index đang dùng.
        cache_size (int): Số entries trong cache.
    """

    elasticsearch: str
    llm_service: str
    index_name: str
    cache_size: int
