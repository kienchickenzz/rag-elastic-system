"""
Parse step - extracts text from PDF files.

Step này extract text từ các file PDF đã tải về.
"""
from src.rag.core.context import PipelineContext
from src.rag.core.step.base import PipelineStep
from src.rag.core.ingestion.pdf_parser import PDFParser


class ParseStep(PipelineStep):
    """
    Parse PDF files to extract text.

    Step thứ hai trong pipeline, chuyển đổi PDF thành text.
    """

    def __init__(self, parser: PDFParser = None):
        """
        Khởi tạo ParseStep.

        Args:
            parser (PDFParser): Parser để extract text từ PDF.
                Nếu None, sẽ tạo instance mới.
        """
        self.parser = parser or PDFParser()

    @property
    def name(self) -> str:
        """
        Tên step cho logging.

        Returns:
            str: "ParseStep"
        """
        return "ParseStep"

    def can_execute(self, context: PipelineContext) -> bool:
        """
        Kiểm tra điều kiện để chạy step.

        Chạy khi có raw_files hoặc sample_text.

        Args:
            context (PipelineContext): Context hiện tại.

        Returns:
            bool: True nếu nên chạy step.
        """
        return bool(context.raw_files) or bool(context.sample_text)

    def execute(self, context: PipelineContext) -> PipelineContext:
        """
        Parse PDFs hoặc sample text.

        Args:
            context (PipelineContext): Context chứa raw_files hoặc sample_text.

        Returns:
            PipelineContext: Context với parsed_docs đã được cập nhật.
        """
        if context.source_type == "sample" and context.sample_text:
            # Handle sample text input
            filename = context.metadata.get("filename", "sample.txt")
            context.parsed_docs = [{
                "file_id": "sample_id",
                "filename": filename,
                "text": context.sample_text,
                "file_url": "",
                "extraction_success": True,
            }]
        else:
            # Parse actual PDF files
            parsed = self.parser.parse_multiple_pdfs(context.raw_files)
            context.parsed_docs = [doc for doc in parsed if doc["extraction_success"]]

        context.metadata["docs_parsed"] = len(context.parsed_docs)
        return context
