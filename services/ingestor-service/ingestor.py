# ingestor.py
import os
import sys
import datetime
import logging

from config import *
from utils.helpers import compute_file_hash, read_state_file, update_state_file, chunk_text, batch, safe_upsert
from utils.connection import wait_for_chromadb, connect_chromadb
from utils.embedding import load_model

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("ingestor")

def main():
    if not os.path.exists(CONVERTED_TXT_DIR):
        logger.error(f"[ERROR] Converted text directory '{CONVERTED_TXT_DIR}' does not exist.")
        sys.exit(1)

    processed_files = read_state_file()

    try:
        txt_files = [f for f in os.listdir(CONVERTED_TXT_DIR)
                     if f.endswith(".txt") and f not in processed_files]
    except Exception as e:
        logger.error(f"[ERROR] Could not list text files in '{CONVERTED_TXT_DIR}': {e}")
        sys.exit(1)

    if not txt_files:
        logger.info("[INFO] No new files to ingest. Exiting.")
        sys.exit(0)

    logger.info(f"--- Starting MontyK-Base Text Ingestion ({len(txt_files)} new files) ---")

    # Load embedding model
    model = load_model()

    # Connect to ChromaDB
    wait_for_chromadb(CHROMA_HOST, CHROMA_PORT)
    client, collection = connect_chromadb()

    all_chunks = []

    for file_name in txt_files:
        file_path = os.path.join(CONVERTED_TXT_DIR, file_name)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read().strip()
        except Exception as e:
            logger.error(f"[ERROR] Failed to read file '{file_name}': {e}")
            continue

        if not text:
            logger.warning(f"[WARN] {file_name} is empty. Skipping.")
            continue

        chunks = chunk_text(text)
        if not chunks:
            logger.warning(f"[WARN] No chunks created for '{file_name}'. Skipping.")
            continue

        logger.info(f"-> {file_name}: {len(chunks)} chunks created")

        file_hash = compute_file_hash(file_path)
        ingested_at = datetime.datetime.utcnow().isoformat()
        for idx, chunk in enumerate(chunks, start=1):
            all_chunks.append({
                "chunk_id": idx,
                "filename": file_name,
                "file_hash": file_hash,
                "ingested_at": ingested_at,
                "content": chunk
            })

    if not all_chunks:
        logger.warning("[WARN] No valid chunks to ingest. Exiting.")
        sys.exit(0)

    logger.info(f"-> Creating embeddings and ingesting {len(all_chunks)} chunks...")
    for batch_chunks in batch(all_chunks, BATCH_SIZE):
        contents = [c["content"] for c in batch_chunks]
        try:
            embeddings = model.encode(contents, show_progress_bar=True)
        except Exception as e:
            logger.error(f"[ERROR] Failed to create embeddings for batch: {e}")
            continue

        ids = [f"{c['filename']}-{c['chunk_id']}" for c in batch_chunks]
        documents = contents
        metadatas = [{k: c[k] for k in ["filename", "file_hash", "ingested_at"]} for c in batch_chunks]

        if not safe_upsert(collection, ids, embeddings, documents, metadatas, retries=RETRIES):
            logger.error(f"[ERROR] Failed to ingest batch of {len(batch_chunks)} chunks after {RETRIES} retries.")

    # Update state file
    for file_name in txt_files:
        update_state_file(file_name)

    try:
        logger.info("--- Text Ingestion Complete! ---")
        logger.info(f"Collection '{COLLECTION_NAME}' now contains {collection.count()} items.")
    except Exception as e:
        logger.error(f"[ERROR] Failed to get collection count: {e}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.critical(f"[CRITICAL] Unhandled exception in ingestion: {e}", exc_info=True)
        sys.exit(1)

