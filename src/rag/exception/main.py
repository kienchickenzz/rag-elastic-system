"""
Module định nghĩa custom exceptions cho RAG module.

Cung cấp các exception classes cho các lỗi cụ thể trong RAG workflow.
"""
from http import HTTPStatus
from pydantic import BaseModel

from src.base.exception.api.base import HTTPException, RestException


# =============================================================================
# EXCEPTION PAYLOADS
# =============================================================================

class ElasticsearchErrorPayload(BaseModel):
    """Payload cho Elasticsearch errors."""

    detail: str = "Elasticsearch connection failed"
    elasticsearch_url: str = ""


class LLMServiceErrorPayload(BaseModel):
    """Payload cho LLM service errors."""

    detail: str = "LLM service unavailable"
    service_url: str = ""


class ContentBlockedPayload(BaseModel):
    """Payload khi content bị block bởi guardrails."""

    detail: str = "Content blocked for safety reasons"
    reason: str = ""


class IndexingErrorPayload(BaseModel):
    """Payload cho indexing errors."""

    detail: str = "Document indexing failed"
    documents_processed: int = 0
    errors: int = 0


# =============================================================================
# EXCEPTION CLASSES
# =============================================================================

class ElasticsearchConnectionError(HTTPException):
    """
    Exception khi không thể kết nối Elasticsearch.

    Status: 503 Service Unavailable
    """

    status = HTTPStatus.SERVICE_UNAVAILABLE
    model = ElasticsearchErrorPayload


class LLMServiceUnavailableError(HTTPException):
    """
    Exception khi LLM service không available.

    Status: 503 Service Unavailable
    """

    status = HTTPStatus.SERVICE_UNAVAILABLE
    model = LLMServiceErrorPayload


class ContentBlockedError(HTTPException):
    """
    Exception khi content bị block bởi guardrails.

    Status: 422 Unprocessable Entity
    """

    status = HTTPStatus.UNPROCESSABLE_ENTITY
    model = ContentBlockedPayload


class IndexingFailedError(HTTPException):
    """
    Exception khi indexing thất bại.

    Status: 500 Internal Server Error
    """

    status = HTTPStatus.INTERNAL_SERVER_ERROR
    model = IndexingErrorPayload


class InvalidSearchModeError(HTTPException):
    """
    Exception khi search mode không hợp lệ.

    Status: 400 Bad Request
    """

    status = HTTPStatus.BAD_REQUEST
    model = RestException
