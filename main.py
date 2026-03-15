"""FastAPI main application."""

import logging
import os
from typing import Dict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn


from ..core import Pipeline, PipelineContext
from ..indexing import DocumentIndexer, ElasticsearchClient
from ..retrieval import HybridRetriever, CachedRetriever
from ..generation import LLMClient, AnswerGenerator
from ..steps import FetchStep, ParseStep, ChunkStep, IndexStep

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="RAG System API",
    description="Retrieval-Augmented Generation API with Elasticsearch",
    version="0.1.0"
)

# Global clients
es_client = None
indexer = None
retriever = None
llm_client = None
answer_generator = None


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global es_client, indexer, retriever, llm_client, answer_generator

    es_url = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")

    try:
        es_client = ElasticsearchClient(es_url)
        indexer = DocumentIndexer(es_client)

        # Create base retriever and wrap with cache
        base_retriever = HybridRetriever(es_client)
        retriever = CachedRetriever(base_retriever)

        # Initialize LLM components
        llm_client = LLMClient()
        answer_generator = AnswerGenerator(llm_client)

        logger.info("RAG services initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        raise


class IngestRequest(BaseModel):
    source: str = "sample"
    folder_id: str = ""
    sample_text: str = ""


class QueryRequest(BaseModel):
    question: str
    top_k: int = 5
    search_mode: str = "dense_bm25"  # Options: bm25_only, dense_only, elser_only, dense_bm25, full_hybrid
    generate_answer: bool = True  # Whether to generate LLM answer


@app.get("/healthz")
async def health_check():
    """Health check endpoint."""
    try:
        es_health = es_client.health_check()
        llm_available = llm_client.is_available() if llm_client else False
        
        return {
            "status": "healthy",
            "elasticsearch": es_health["status"],
            "llm_service": "available" if llm_available else "unavailable",
            "services": ["elasticsearch", "api", "llm"]
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {e}")


@app.post("/ingest")
async def ingest_documents(request: IngestRequest):
    """Ingest documents endpoint using Pipeline pattern."""
    try:
        if request.source == "google_drive" and not request.folder_id:
            raise HTTPException(status_code=400, detail="folder_id required for Google Drive source")

        if request.source not in ["sample", "google_drive"]:
            raise HTTPException(status_code=400, detail="Unsupported source type")

        # Build pipeline with all steps
        pipeline = (
            Pipeline("ingest")
            .add_step(FetchStep())
            .add_step(ParseStep())
            .add_step(ChunkStep())
            .add_step(IndexStep(indexer))
        )

        # Create context with input data
        sample_text = request.sample_text or "This is a sample document for testing the RAG system."
        context = PipelineContext(
            folder_id=request.folder_id,
            sample_text=sample_text,
            source_type=request.source,
        )

        # Execute pipeline
        result = pipeline.execute(context)
        return result.to_response()

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {e}")


@app.post("/query")
async def query_documents(request: QueryRequest):
    """Enhanced query endpoint with hybrid search and LLM generation."""
    try:
        # Use the hybrid retriever
        results = retriever.retrieve(
            query=request.question,
            top_k=request.top_k,
            mode=request.search_mode
        )
        
        response = {
            "question": request.question,
            "search_mode": request.search_mode,
            "results": results,
            "total_results": len(results),
            "status": "success"
        }
        
        # Generate LLM answer if requested and available
        if request.generate_answer and answer_generator:
            try:
                llm_response = answer_generator.generate_with_citations(request.question, results)
                response["llm_response"] = llm_response
                logger.info(f"LLM answer generated for query: {request.question[:50]}...")
            except Exception as llm_error:
                logger.warning(f"LLM generation failed: {llm_error}")
                response["llm_response"] = {
                    "answer": "LLM service temporarily unavailable.",
                    "citations": [],
                    "status": "error",
                    "error": str(llm_error)
                }
        
        return response
        
    except Exception as e:
        logger.error(f"Enhanced query failed: {e}")
        raise HTTPException(status_code=500, detail=f"Query failed: {e}")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)