"""
DTOs cho RAG search endpoint.

Module này định nghĩa request/response models cho hybrid search.
"""
from typing import List, Literal

from pydantic import Field

from src.base.dto.main import RequestBase, ResponseBase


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
        file_url (str): URL file gốc.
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
