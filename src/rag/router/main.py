"""
RAG Router entry point.

Module này combine các sub-routers thành một router chính với prefix /rag:
- health: Health check endpoint
- indexing: Document indexing endpoints
- query: Search và generation endpoints
"""
from fastapi import APIRouter

from src.rag.router.health import router as health_router
from src.rag.router.indexing import router as indexing_router
from src.rag.router.query import router as query_router


router = APIRouter(prefix="/rag")

router.include_router(health_router)
router.include_router(indexing_router)
router.include_router(query_router)
