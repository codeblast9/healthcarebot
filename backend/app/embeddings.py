import logging
from langchain_huggingface import HuggingFaceEmbeddings
from app.config import settings

logger = logging.getLogger(__name__)
_embeddings = None


def get_embeddings() -> HuggingFaceEmbeddings:
    """
    Returns singleton HuggingFace embeddings.

    all-MiniLM-L6-v2:
      - 384-dimensional vectors
      - Runs on CPU, no GPU needed
      - normalize_embeddings=True → unit vectors
        → dot product == cosine similarity in FAISS
      - Downloaded once, cached in ~/.cache/huggingface
    """
    global _embeddings
    if _embeddings is None:
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        _embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,   # from config, not hardcoded
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
        logger.info("✓ Embeddings loaded successfully")
    return _embeddings