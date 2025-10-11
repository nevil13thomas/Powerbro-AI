# embedding.py
import logging
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL

logger = logging.getLogger("ingestor")

def load_model():
    """Load embedding model."""
    try:
        logger.info(f"-> Loading embedding model: {EMBEDDING_MODEL}")
        model = SentenceTransformer(EMBEDDING_MODEL)
        return model
    except Exception as e:
        logger.error(f"[ERROR] Failed to load embedding model '{EMBEDDING_MODEL}': {e}")
        raise

