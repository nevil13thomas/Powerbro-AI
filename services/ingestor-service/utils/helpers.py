# helpers.py
import os
import time
import hashlib
import logging
from typing import List
from config import STATE_FILE, BATCH_SIZE, RETRIES

logger = logging.getLogger("ingestor")

def compute_file_hash(file_path: str) -> str:
    """Compute SHA256 hash of a text file."""
    try:
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    except Exception as e:
        logger.error(f"[ERROR] Failed to compute hash for {file_path}: {e}")
        return "HASH_ERROR"

def read_state_file() -> set:
    """Load already processed file names."""
    if not os.path.exists(STATE_FILE):
        return set()
    try:
        with open(STATE_FILE, "r") as f:
            return set(line.strip() for line in f if line.strip())
    except Exception as e:
        logger.error(f"[ERROR] Could not read state file '{STATE_FILE}': {e}")
        return set()

def update_state_file(file_name: str):
    """Mark a file as processed, only if the state file exists."""
    if not os.path.exists(STATE_FILE):
        logger.warning(f"[WARN] State file '{STATE_FILE}' does not exist. Skipping update for '{file_name}'.")
        return

    try:
        with open(STATE_FILE, "a") as f:
            f.write(f"{file_name}\n")
    except Exception as e:
        logger.error(f"[ERROR] Could not update state file '{STATE_FILE}' with {file_name}: {e}")

def chunk_text(text: str, max_length: int = 500) -> List[str]:
    """Split text into chunks of max_length characters, preserving sentences."""
    import re
    try:
        sentences = re.split(r'(?<=[.!?]) +', text)
        chunks = []
        current_chunk = ""
        for s in sentences:
            if len(current_chunk) + len(s) <= max_length:
                current_chunk += (" " if current_chunk else "") + s
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = s
        if current_chunk:
            chunks.append(current_chunk.strip())
        return chunks
    except Exception as e:
        logger.error(f"[ERROR] Failed to chunk text: {e}")
        return []

def batch(iterable, n=BATCH_SIZE):
    """Yield successive n-sized chunks from iterable."""
    for i in range(0, len(iterable), n):
        yield iterable[i:i+n]

def safe_upsert(collection, ids, embeddings, documents, metadatas, retries=RETRIES):
    """Upsert with retries and exponential backoff."""
    for attempt in range(retries):
        try:
            collection.upsert(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
            return True
        except Exception as e:
            logger.error(f"[ERROR] Upsert failed (attempt {attempt+1}/{retries}): {e}")
            time.sleep(2 ** attempt)
    return False

