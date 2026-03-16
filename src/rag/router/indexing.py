"""
Router xử lý RAG indexing endpoints.

Module này định nghĩa các endpoints cho document indexing:
- Index từ Google Drive public folder
- Index text trực tiếp (testing/demo)
"""
import logging

from fastapi import APIRouter

from src.base.dependency_injection import Injects

from src.rag.doc import Tags
from src.rag.dto.main import (
    IndexFromDriveRequest,
    IndexFromTextRequest,
    IndexingResponse,
)
from src.rag.core.context import PipelineContext
from src.rag.core.pipeline import Pipeline


logger = logging.getLogger("app")

router = APIRouter(tags=[Tags.RAG_INDEXING])


@router.post(
    "/index/drive",
    response_model=IndexingResponse,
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
