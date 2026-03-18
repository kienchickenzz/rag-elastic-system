"""
Fetch step - downloads PDFs from Google Drive.

Step này tải các file PDF từ Google Drive folder
sử dụng Service Account authentication.
"""
from src.rag.core.context import PipelineContext
from src.rag.core.step.base import PipelineStep
from src.rag.core.ingestion.google_drive_client import GoogleDriveClient


class FetchStep(PipelineStep):
    """
    Fetch PDFs from Google Drive.

    Step đầu tiên trong pipeline, tải files từ Google Drive
    sử dụng Service Account để authenticate.
    """

    def __init__(self, client: GoogleDriveClient = None):
        """
        Khởi tạo FetchStep.

        Args:
            client (GoogleDriveClient): Client để tải files.
                Nếu None, sẽ tạo instance mới với credentials từ env.
        """
        self.client = client or GoogleDriveClient()

    @property
    def name(self) -> str:
        """
        Tên step cho logging.

        Returns:
            str: "FetchStep"
        """
        return "FetchStep"

    def can_execute(self, context: PipelineContext) -> bool:
        """
        Kiểm tra điều kiện để chạy step.

        Chỉ chạy khi source_type là google_drive và có folder_id.

        Args:
            context (PipelineContext): Context hiện tại.

        Returns:
            bool: True nếu nên chạy step.
        """
        return context.source_type == "google_drive" and bool(context.folder_id)

    def execute(self, context: PipelineContext) -> PipelineContext:
        """
        Tải PDFs từ Google Drive folder.

        Args:
            context (PipelineContext): Context chứa folder_id.

        Returns:
            PipelineContext: Context với raw_files đã được cập nhật.
        """
        pdf_files = self.client.fetch_pdfs_from_folder(context.folder_id)
        context.raw_files = pdf_files
        context.metadata["files_fetched"] = len(pdf_files)
        return context
