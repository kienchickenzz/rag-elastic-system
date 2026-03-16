"""
DTOs cho RAG health check endpoint.

Module này định nghĩa response model cho health/status checking.
"""
from src.base.dto.main import ResponseBase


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
