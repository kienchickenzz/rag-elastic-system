"""
Index step - indexes chunks to Elasticsearch.

Step này index các chunks vào Elasticsearch với embeddings.
"""
from src.rag.core.context import PipelineContext
from src.rag.core.step.base import PipelineStep
from src.rag.core.indexing.indexer import DocumentIndexer


class IndexStep(PipelineStep):
    """
    Index chunks to Elasticsearch.

    Step cuối trong pipeline, lưu chunks vào Elasticsearch
    với dense embeddings và ELSER sparse embeddings.
    """

    def __init__(self, indexer: DocumentIndexer):
        """
        Khởi tạo IndexStep.

        Args:
            indexer (DocumentIndexer): Indexer để index chunks vào ES.
        """
        self.indexer = indexer

    @property
    def name(self) -> str:
        """
        Tên step cho logging.

        Returns:
            str: "IndexStep"
        """
        return "IndexStep"

    def can_execute(self, context: PipelineContext) -> bool:
        """
        Kiểm tra điều kiện để chạy step.

        Chạy khi có all_chunks.

        Args:
            context (PipelineContext): Context hiện tại.

        Returns:
            bool: True nếu nên chạy step.
        """
        return bool(context.all_chunks)

    def execute(self, context: PipelineContext) -> PipelineContext:
        """
        Index chunks vào Elasticsearch.

        Args:
            context (PipelineContext): Context chứa all_chunks.

        Returns:
            PipelineContext: Context với indexed_count và error_count đã được cập nhật.
        """
        result = self.indexer.index_chunks(context.all_chunks)
        context.indexed_count = result["indexed"]
        context.error_count = result["errors"]
        return context
