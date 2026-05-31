"""
retriever.py

similarity_search_with_score returns (Document, score) pairs.
With DistanceStrategy.COSINE + normalized embeddings:
  score closer to 1.0 = more similar
  score closer to 0.0 = not relevant at all

Threshold 0.3 means: only use chunks that are at least
30% semantically similar to the question.
Below that = noise = better to return nothing and say "not found".
"""

import logging
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun

from app.config import settings
from app.pipeline.store import get_store

logger = logging.getLogger(__name__)


def retrieve(question: str) -> list[Document]:
    """
    Returns chunks above the similarity threshold only.
    Empty list = Gemini will say "not found in documents".
    """
    print("RETRIEVE FUNCTION CALLED")
    store: FAISS | None = get_store()
    if store is None:
        logger.warning("No FAISS index exists yet.")
        return []

    results_with_scores = store.similarity_search_with_score(
        query=question,
        k=settings.TOP_K_RESULTS,
    )


    filtered = []
    for doc, score in results_with_scores:
        print(doc)
        print(score)
        logger.info(
            f"Chunk score: {score:.4f} | "
            f"source: {doc.metadata.get('source')} | "
            f"page: {doc.metadata.get('page')} | "
            f"{'✓ kept' if score >= settings.SIMILARITY_THRESHOLD else '✗ filtered'}"
        )
        if score >= settings.SIMILARITY_THRESHOLD:
            filtered.append(doc)

    logger.info(
        f"Retrieved {len(filtered)}/{len(results_with_scores)} chunks "
        f"above threshold {settings.SIMILARITY_THRESHOLD}"
    )
    return filtered


def get_retriever():
    """LangChain-compatible retriever for use in rag_chain.py."""
    store = get_store()
    if store is None:
        return _EmptyRetriever()

    # Use score_threshold directly in LangChain retriever
    return store.as_retriever(
        
        search_kwargs={
            "k": settings.TOP_K_RESULTS,
            
        },
    )
    


class _EmptyRetriever(BaseRetriever):
    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        return []