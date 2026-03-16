"""
DTOs cho RAG generation endpoint.

Module này định nghĩa request/response models cho answer generation với LLM.
"""
from typing import List, Optional

from pydantic import Field

from src.base.dto.main import RequestBase, ResponseBase
from src.rag.dto.search import SearchMode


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
        chunk_id (str): ID của chunk.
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
        query (Optional[str]): Query gốc.
    """

    answer: str
    citations: List[Citation] = Field(default_factory=list)
    status: str
    model_used: str
    query: Optional[str] = None
