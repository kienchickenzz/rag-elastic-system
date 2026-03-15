"""
Entry point của FastAPI application.

Module này khởi tạo FastAPI app với các cấu hình:
- Load environment variables từ .env
- Setup AppInitializer để quản lý lifecycle
- Register tất cả routers từ các modules (health, rag, ...)
- Cấu hình OpenAPI documentation với tags từ các modules
"""
# =============================================================================
# QUAN TRỌNG: Khởi tạo logger TRƯỚC tất cả các import khác
# Điều này đảm bảo logger "app" có handlers khi các module khác import nó
# =============================================================================
from pathlib import Path
from src.logger.LoggerConfig import LoggerConfig
from src.logger.LoggerFactory import LoggerFactory

_logger_config = LoggerConfig(project_root=Path(__file__).parent.parent)
_logger_factory = LoggerFactory(_logger_config)
_logger_factory.get_instance()

# =============================================================================
# Các import còn lại (sau khi logger đã được khởi tạo)
# =============================================================================
from os import environ

from dotenv import load_dotenv

from src.base.app import create_fastapi_app
from src.config import Config
from src.initializer import AppInitializer

# Import routers
from src.rag.router.main import router as rag_router

# Import tags
from src.rag.doc import Tags as RagTags


# Load environment variables
load_dotenv('.env')
config = Config(environ)

# Combine OpenAPI tags từ tất cả modules
openapi_tags = (
    *RagTags.get_docs(),
)

# Khởi tạo FastAPI application
app = create_fastapi_app(
    config=config,
    initializer=AppInitializer,
    title="RAG Elasticsearch API",
    description="RAG system with hybrid search (BM25 + Dense + ELSER) and LLM generation",
    version="0.1.0",
    team_name="core",
    team_url="https://invalid-address.ee",
    openapi_tags=openapi_tags,
)

# Register routers từ các modules
app.include_router(rag_router)
