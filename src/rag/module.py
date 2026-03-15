"""
RAG module cho dependency injection.

Module này implement IModule interface để đăng ký
tất cả dependencies cần thiết cho RAG system.
"""
import logging

from src.base.module import IModule, ModuleContext, ModuleDependencies

from src.rag.core.indexing.elastic_client import ElasticsearchClient
from src.rag.core.indexing.indexer import DocumentIndexer
from src.rag.core.retrieval.retriever import HybridRetriever
from src.rag.core.retrieval.cached_retriever import CachedRetriever
from src.rag.core.generation.llm_client import LLMClient
from src.rag.core.generation.generator import AnswerGenerator

from src.rag.core.pipeline import Pipeline
from src.rag.core.step.fetch_step import FetchStep
from src.rag.core.step.parse_step import ParseStep
from src.rag.core.step.chunk_step import ChunkStep
from src.rag.core.step.index_step import IndexStep

logger = logging.getLogger("app")


class RagModule(IModule):
    """
    Module đăng ký RAG dependencies.

    Dependencies được đăng ký:
    - es_client: ElasticsearchClient
    - indexer: DocumentIndexer
    - retriever: CachedRetriever (wraps HybridRetriever)
    - generator: AnswerGenerator
    - indexing_pipeline: Pipeline cho document ingestion
    """

    def __init__(self) -> None:
        """Khởi tạo RagModule với placeholder cho cleanup."""
        self._es_client: ElasticsearchClient | None = None

    async def initialize(self, context: ModuleContext) -> ModuleDependencies:
        """
        Khởi tạo và đăng ký dependencies cho RAG system.

        Args:
            context (ModuleContext): Shared context chứa config.

        Returns:
            ModuleDependencies: Services đã khởi tạo.
        """
        config = context.config

        # Config values
        elasticsearch_url = config.get_config(
            "ELASTICSEARCH_URL",
            "http://localhost:9200"
        )
        index_name = config.get_config("RAG_INDEX_NAME", "rag_documents")
        llm_url = config.get_config("LLM_SERVICE_URL", "http://ollama:11434")
        llm_model = config.get_config("LLM_MODEL_NAME", "tinyllama")

        logger.info(f"Initializing RAG module with ES: {elasticsearch_url}")

        # Elasticsearch client
        self._es_client = ElasticsearchClient(elasticsearch_url=elasticsearch_url)

        # Indexer
        indexer = DocumentIndexer(
            es_client=self._es_client,
            index_name=index_name,
        )

        # Retriever với caching
        base_retriever = HybridRetriever(
            es_client=self._es_client,
            index_name=index_name,
        )
        retriever = CachedRetriever(base_retriever=base_retriever)

        # LLM và Generator
        llm_client = LLMClient(base_url=llm_url, model=llm_model)
        generator = AnswerGenerator(llm_client=llm_client)

        # Indexing pipeline
        indexing_pipeline = (
            Pipeline(name="document_indexing")
            .add_step(FetchStep())
            .add_step(ParseStep())
            .add_step(ChunkStep())
            .add_step(IndexStep(indexer=indexer))
        )

        logger.info("RAG module initialized successfully")

        return ModuleDependencies(
            services={
                "es_client": self._es_client,
                "indexer": indexer,
                "retriever": retriever,
                "generator": generator,
                "indexing_pipeline": indexing_pipeline,
                "llm_client": llm_client,
            },
            repositories={}
        )

    async def shutdown(self) -> None:
        """
        Cleanup khi app shutdown.

        Đóng Elasticsearch connections.
        """
        if self._es_client and self._es_client.client:
            logger.info("Closing Elasticsearch connection...")
            self._es_client.client.close()
