"""
store.py — Step 3 of the RAG pipeline

Responsibility: Manage the FAISS vector index on disk.

Why FAISS over ChromaDB here:
  - Pure C++ library — no server, no network calls, no Windows hangs
  - Fast cosine similarity search on CPU
  - LangChain wraps it cleanly

Cosine similarity with FAISS:
  - We normalize embeddings at generation time (normalize_embeddings=True)
  - Normalized vectors: cosine similarity = dot product
  - FAISS IndexFlatIP (inner product) on normalized vectors = cosine search
  - LangChain handles this via DistanceStrategy.COSINE
"""

import os
import logging

from langchain_community.vectorstores import FAISS
from langchain_community.vectorstores.utils import DistanceStrategy
from langchain_core.documents import Document

from app.config import settings
from app.embeddings import get_embeddings

logger = logging.getLogger(__name__)

# Where the FAISS index lives on disk
FAISS_INDEX_PATH = settings.FAISS_INDEX_PATH

# Module-level singleton — loaded once, reused everywhere
_faiss_store: FAISS | None = None


def load_store() -> FAISS | None:
    """
    Loads the FAISS index from disk if it exists.
    Returns None if no documents have been ingested yet.
    Called once at startup.
    """
    global _faiss_store

    if _faiss_store is not None:
        return _faiss_store

    if os.path.exists(FAISS_INDEX_PATH):
        logger.info("Loading FAISS index from disk...")
        _faiss_store = FAISS.load_local(
            folder_path=FAISS_INDEX_PATH,
            embeddings=get_embeddings(),
            allow_dangerous_deserialization=True,
            distance_strategy=DistanceStrategy.COSINE,
        )
        logger.info("✓ FAISS index loaded.")
    else:
        logger.info("No FAISS index yet — will create on first ingest.")

    return _faiss_store


def get_store() -> FAISS | None:
    """Returns the current in-memory FAISS store. None if not yet created."""
    return _faiss_store


def add_documents(chunks: list[Document]) -> None:
    """
    Adds new document chunks to the FAISS index.
    Creates a new index if one doesn't exist yet.
    Always saves to disk after adding.
    """
    global _faiss_store

    if _faiss_store is None:
        logger.info("Creating new FAISS index...")
        _faiss_store = FAISS.from_documents(
            documents=chunks,
            embedding=get_embeddings(),
            distance_strategy=DistanceStrategy.COSINE,
        )
    else:
        logger.info("Adding to existing FAISS index...")
        _faiss_store.add_documents(chunks)

    _save()


def _save() -> None:
    """Persists the FAISS index to disk."""
    os.makedirs(os.path.dirname(FAISS_INDEX_PATH) or ".", exist_ok=True)
    _faiss_store.save_local(FAISS_INDEX_PATH)
    logger.info("✓ FAISS index saved.")