"""
Module định nghĩa OpenAPI tags cho RAG module.

Cung cấp tags để nhóm các endpoints RAG trong Swagger documentation.
"""
from src.base.doc import Tag, TagEnum


class Tags(TagEnum):
    """
    Enum chứa các tags cho RAG module.

    Tags được sử dụng để nhóm các endpoints trong OpenAPI/Swagger documentation.
    """

    RAG_INDEXING = Tag(
        name="RAG Indexing",
        description="Document indexing endpoints - ingest, chunk, and index documents to Elasticsearch",
    )

    RAG_SEARCH = Tag(
        name="RAG Search",
        description="Hybrid search endpoints - BM25, dense embeddings, and ELSER retrieval",
    )

    RAG_GENERATION = Tag(
        name="RAG Generation",
        description="Answer generation endpoints - LLM-powered responses with citations",
    )
