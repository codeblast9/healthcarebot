"""
chunker.py — Step 2 of the RAG pipeline

Responsibility: Split extracted page texts into smaller overlapping chunks.

Why chunking matters:
  - LLMs have a context window limit
  - Smaller chunks = more precise retrieval
  - Overlap ensures sentences split across chunk boundaries aren't lost

Input : list of page dicts from extractor.py
Output: list of LangChain Document objects ready for embedding
"""

import logging
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from app.config import settings

logger = logging.getLogger(__name__)


def chunk_pages(pages: list[dict], filename: str) -> list[Document]:
    """
    Takes the output of extract_pages() and splits each page into chunks.

    RecursiveCharacterTextSplitter tries to split on paragraph breaks first,
    then sentences, then words — preserving as much semantic meaning as possible.

    Each chunk carries metadata so we can trace it back to its source page.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,       # max chars per chunk 
        chunk_overlap=settings.CHUNK_OVERLAP, # overlap between chunks 
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    all_chunks = []

    for page in pages:
        # Split this page's text into chunks
        texts = splitter.split_text(page["text"])

        for text in texts:
            all_chunks.append(Document(
                page_content=text,
                metadata={
                    "source":            filename,
                    "page":              page["page"],
                    "extraction_method": page["method"],
                }
            ))

    logger.info(f"[{filename}] {len(pages)} pages → {len(all_chunks)} chunks")
    return all_chunks