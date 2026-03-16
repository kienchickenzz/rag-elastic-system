"""
DTOs cho RAG indexing endpoints.

Module này định nghĩa request/response models cho document indexing.
"""
from typing import List

from pydantic import Field

from src.base.dto.main import RequestBase, ResponseBase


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
        source (str): Nguồn dữ liệu.
    """

    status: str
    documents_processed: int
    chunks_indexed: int
    errors: int
    error_messages: List[str] = Field(default_factory=list)
    source: str = "google_drive"
