"""
Chunk step - splits documents into smaller pieces.

Step này chia nhỏ documents thành các chunks để indexing.
"""
from src.rag.core.context import PipelineContext
from src.rag.core.step.base import PipelineStep
from src.rag.core.ingestion.enhanced_chunker import EnhancedChunker


class ChunkStep(PipelineStep):
    """
    Chunk documents into smaller pieces.

    Step thứ ba trong pipeline, chia nhỏ text thành chunks.
    """

    def __init__(
        self,
        chunker: EnhancedChunker = None,
        chunk_size: int = 300,
        chunk_overlap: int = 50,
    ):
        """
        Khởi tạo ChunkStep.

        Args:
            chunker (EnhancedChunker): Chunker để chia nhỏ text.
                Nếu None, sẽ tạo instance mới.
            chunk_size (int): Kích thước mỗi chunk (tokens).
            chunk_overlap (int): Số tokens overlap giữa các chunks.
        """
        self.chunker = chunker or EnhancedChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

    @property
    def name(self) -> str:
        """
        Tên step cho logging.

        Returns:
            str: "ChunkStep"
        """
        return "ChunkStep"

    def can_execute(self, context: PipelineContext) -> bool:
        """
        Kiểm tra điều kiện để chạy step.

        Chạy khi có parsed_docs.

        Args:
            context (PipelineContext): Context hiện tại.

        Returns:
            bool: True nếu nên chạy step.
        """
        return bool(context.parsed_docs)

    def execute(self, context: PipelineContext) -> PipelineContext:
        """
        Chia nhỏ documents thành chunks.

        Args:
            context (PipelineContext): Context chứa parsed_docs.

        Returns:
            PipelineContext: Context với chunked_docs và all_chunks đã được cập nhật.
        """
        chunked_docs = []
        all_chunks = []

        for doc in context.parsed_docs:
            chunked = self.chunker.chunk_document(doc)
            chunked_docs.append(chunked)
            all_chunks.extend(chunked.get("chunks", []))

        context.chunked_docs = chunked_docs
        context.all_chunks = all_chunks
        context.metadata["total_chunks"] = len(all_chunks)
        return context
