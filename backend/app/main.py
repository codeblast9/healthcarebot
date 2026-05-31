import os
import uuid
import logging
import shutil
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from langchain_core.runnables.history import RunnableWithMessageHistory

from app.config import settings
from app.database import engine, get_db
from app.models import Base, IngestionLog
from app.history import get_session_history

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ── Startup ───────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs once at startup.
    Pre-loads all heavy models so no request ever triggers a cold load.
    """
    os.makedirs(settings.DATA_DIR, exist_ok=True)
    os.makedirs(settings.VECTOR_STORE_DIR, exist_ok=True)
    Base.metadata.create_all(bind=engine)   # creates SQLite tables

    logger.info("Pre-loading models...")
    from app.embeddings import get_embeddings
    from app.llm import get_llm
    from app.chain.rag_chain import get_rag_chain
    from app.pipeline.store import load_store
    get_embeddings()   # loads all-MiniLM-L6-v2 once
    get_llm()          # initializes Gemini 1.5 Flash once
    load_store()       # loads FAISS index from disk if it exists
    get_rag_chain()    # builds LangChain RAG chain once

    logger.info("✓ App ready.")
    yield
    logger.info("Shutting down.")


# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Healthcare AI Assistant",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],   # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response Models ─────────────────────────────────────────────────

class AskRequest(BaseModel):
    question: str  = Field(..., min_length=3)
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))


class SourceChunk(BaseModel):
    document: str
    page: int
    chunk: str


class AskResponse(BaseModel):
    session_id: str
    answer: str
    sources: list[SourceChunk]
    confidence: str


class IngestionLogResponse(BaseModel):
    id: int
    filename: str
    total_pages: int
    total_chunks: int
    pypdf_pages: int
    ocr_pages: int
    failed_pages: int
    ingested_by: str
    status: str
    error_message: str | None
    ingested_at: datetime

    class Config:
        from_attributes = True


# ── Singleton conversational chain ────────────────────────────────────────────

_conversational_chain = None


def get_conversational_chain() -> RunnableWithMessageHistory:
    """
    Built once on first call, reused on every /ask request.
    Wraps the RAG chain with SQLite-backed session history.
    """
    global _conversational_chain
    if _conversational_chain is None:
        from app.chain.rag_chain import get_rag_chain
        _conversational_chain = RunnableWithMessageHistory(
            get_rag_chain(),
            get_session_history,
            input_messages_key="input",
            history_messages_key="chat_history",
            output_messages_key="answer",
        )
        logger.info("✓ Conversational chain initialized.")
    return _conversational_chain


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


@app.post("/ingest", response_model=IngestionLogResponse)
async def ingest(
    file: UploadFile = File(...),
    ingested_by: str = Form(default="anonymous"),
    force: bool = Form(default=False),
    db: Session = Depends(get_db),
):
    """
    Accepts a PDF upload.
    Runs: page extraction → chunking → embedding → FAISS store.
    Logs result to SQLite.

    force=false → returns 409 if file already ingested successfully.
    force=true  → re-ingests regardless.
    """
    from app.pipeline.ingestor import run_ingestion
    from app.chain.rag_chain import reset_rag_chain

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # Duplicate guard
    if not force:
        existing = db.query(IngestionLog).filter(
            IngestionLog.filename == file.filename,
            IngestionLog.status == "success",
        ).first()
        if existing:
            raise HTTPException(
                status_code=409,
                detail=f"'{file.filename}' already ingested. Pass force=true to re-ingest.",
            )

    filepath = os.path.join(settings.DATA_DIR, file.filename)
    try:
        with open(filepath, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {e}")

    log_entry = IngestionLog(
        filename=file.filename,
        ingested_by=ingested_by,
        total_pages=0,
        total_chunks=0,
        pypdf_pages=0,
        ocr_pages=0,
        failed_pages=0,
        status="failed",
    )

    try:
        result = run_ingestion(filepath, file.filename)
        log_entry.total_pages  = result["pages"]
        log_entry.total_chunks = result["chunks"]
        log_entry.pypdf_pages  = result["pypdf_pages"]
        log_entry.ocr_pages    = result["ocr_pages"]
        log_entry.failed_pages = result["failed_pages"]
        log_entry.status       = "success"
        reset_rag_chain()   # rebuild chain with updated FAISS index
    except Exception as e:
        log_entry.error_message = str(e)
        logger.error(f"Ingestion failed for {file.filename}: {e}")
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)
        raise HTTPException(status_code=500, detail=str(e))

    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry


@app.get("/ingestions", response_model=list[IngestionLogResponse])
def list_ingestions(db: Session = Depends(get_db)):
    """Returns all ingestion logs ordered by most recent first."""
    return db.query(IngestionLog).order_by(IngestionLog.ingested_at.desc()).all()


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    """
    Main Q&A endpoint.
    Conversational RAG with SQLite-backed session history.
    Pass session_id in follow-up requests to maintain chat history.
    Auto-generates session_id if not provided.
    """
    question   = request.question.strip()
    session_id = request.session_id
    logger.info(f"[{session_id}] Question: {question}")

    try:
        chain  = get_conversational_chain()
        result = chain.invoke(
            {"input": question},
            config={"configurable": {"session_id": session_id}},
        )

        answer       = result.get("answer", "")
        context_docs = result.get("context", [])

        sources = []
        seen    = set()
        for doc in context_docs:
            src     = doc.metadata.get("source", "unknown")
            page    = doc.metadata.get("page", 0)
            preview = doc.page_content[:300]
            key     = (src, page, preview[:50])
            if key not in seen:
                seen.add(key)
                sources.append(SourceChunk(document=src, page=page, chunk=preview))

        if len(sources) >= 3:
            confidence = "high"
        elif len(sources) >= 1:
            confidence = "medium"
        else:
            confidence = "low"

        logger.info(f"[{session_id}] Sources: {len(sources)} | Confidence: {confidence}")

        return AskResponse(
            session_id=session_id,
            answer=answer,
            sources=sources,
            confidence=confidence,
        )
    except Exception as e:
        logger.error(f"[{session_id}] Error: {e}")
        raise HTTPException(status_code=500, detail="Error processing question.")


@app.delete("/session/{session_id}")
def clear_session(session_id: str):
    """Clears chat history for a session from SQLite."""
    history = get_session_history(session_id)
    history.clear()
    logger.info(f"Session cleared: {session_id}")
    return {"status": "cleared", "session_id": session_id}