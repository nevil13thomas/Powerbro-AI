#!/usr/bin/env python3
import logging
import sys
import chromadb # Make sure chromadb is imported
from config import COLLECTION_NAME, CHROMA_HOST, CHROMA_PORT # Import host/port

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("verify_db")

def main():
    try:
        logger.info(f"Connecting to ChromaDB server at {CHROMA_HOST}:{CHROMA_PORT}...")
        # Use HttpClient to connect to the dedicated server
        client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
        collection = client.get_or_create_collection(name=COLLECTION_NAME)

        total_items = collection.count()
        logger.info(f"✅ Collection '{COLLECTION_NAME}' contains {total_items} items.")

        if total_items == 0:
            logger.info("No documents available in the collection yet.")
            return

        # Fetch a few sample documents
        sample_count = min(5, total_items)
        results = collection.get(limit=sample_count)

        logger.info(f"Showing up to {sample_count} sample chunks:")
        for idx, (doc_id, content, metadata) in enumerate(
            zip(results['ids'], results['documents'], results['metadatas']), 1
        ):
            logger.info(f"{idx}. ID: {doc_id}, Metadata: {metadata}, Content Preview: {content[:50]}...")

    except Exception as e:
        logger.error(f"❌ Could not connect to ChromaDB: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
