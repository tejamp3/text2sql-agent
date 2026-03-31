# app/api/routes.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.agent.orchestrator import run_pipeline
from app.db.schema_loader import get_schema_description
from app.llm.mistral_client import test_llm_connection
from app.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


class QueryRequest(BaseModel):
    question: str


@router.get("/health")
def health_check():
    """Check if the API and LLM are running."""
    llm_ok = test_llm_connection()
    return {
        "api"   : "running",
        "llm"   : "connected" if llm_ok else "disconnected",
        "status": "healthy"   if llm_ok else "degraded"
    }


@router.post("/query")
def handle_query(request: QueryRequest):
    """Main endpoint — takes a question, returns SQL + results."""
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    logger.info(f"API received question: {request.question}")
    result = run_pipeline(request.question)
    return result


@router.get("/schema")
def get_schema():
    """Returns the full database schema — useful for frontend display."""
    return {"schema": get_schema_description()}