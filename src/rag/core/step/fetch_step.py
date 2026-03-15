"""
Fetch step - downloads PDFs from Google Drive.

Step này tải các file PDF từ một Google Drive public folder.
"""
from src.rag.core.context import PipelineContext
from src.rag.core.step.base import PipelineStep
from src.rag.core.ingestion.public_drive_client import PublicGoogleDriveClient


class FetchStep(PipelineStep):
    """
    Fetch PDFs from Google Drive.

    Step đầu tiên trong pipeline, tải files từ Google Drive.
    """

    def __init__(self, client: PublicGoogleDriveClient = None):
        """
        Khởi tạo FetchStep.

        Args:
            client (PublicGoogleDriveClient): Client để tải files.
                Nếu None, sẽ tạo instance mới.
        """
        self.client = client or PublicGoogleDriveClient()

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
        pdf_files = self.client.fetch_pdfs_from_public_folder(context.folder_id)
        context.raw_files = pdf_files
        context.metadata["files_fetched"] = len(pdf_files)
        return context
