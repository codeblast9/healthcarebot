"""
ingestor.py — Orchestrator

Responsibility: Coordinate the full ingestion pipeline.
Does NOT implement any logic itself — just calls the right
functions in the right order.

Flow:
  extractor.extract_pages()   → raw page texts
        ↓
  chunker.chunk_pages()       → Document chunks
        ↓
  store.add_documents()       → stored in FAISS + saved to disk
"""

import logging
from app.pipeline import extractor, chunker, store

logger = logging.getLogger(__name__)


def run_ingestion(filepath: str, filename: str) -> dict:
    """
    Full ingestion pipeline for a single PDF.
    Returns stats for SQLite logging.
    """
    # Step 1 — Extract text from each page
    pages = extractor.extract_pages(filepath, filename)

    if not pages:
        raise ValueError(
            f"No text could be extracted from '{filename}'. "
            f"Check if the file is corrupted or password-protected."
        )

    # Step 2 — Chunk the extracted pages
    chunks = chunker.chunk_pages(pages, filename)

    # Step 3 — Embed and store in FAISS
    store.add_documents(chunks)

    # Compute stats for logging
    pypdf_pages  = sum(1 for p in pages if p["method"] == "pypdf")
    ocr_pages    = sum(1 for p in pages if p["method"] == "gemini_ocr")
    failed_pages = sum(1 for p in pages if p["method"] == "failed")

    return {
        "pages":        len(pages),
        "chunks":       len(chunks),
        "pypdf_pages":  pypdf_pages,
        "ocr_pages":    ocr_pages,
        "failed_pages": failed_pages,
    }