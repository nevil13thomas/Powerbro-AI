# connection.py
import sys
import time
import logging
import http.client
import chromadb
from config import CHROMA_HOST, CHROMA_PORT, COLLECTION_NAME

logger = logging.getLogger("ingestor")

def wait_for_chromadb(host: str, port: int, retries=10, delay=3):
    """Wait until ChromaDB heartbeat is reachable."""
    for attempt in range(1, retries+1):
        try:
            conn = http.client.HTTPConnection(host, port, timeout=5)
            conn.request("GET", "/api/v1/heartbeat")
            res = conn.getresponse()
            if res.status == 200:
                logger.info(f"[INFO] ChromaDB is ready! (Attempt {attempt})")
                return True
            else:
                logger.warning(f"[WARN] Heartbeat returned {res.status}")
        except Exception as e:
            logger.warning(f"[WARN] ChromaDB heartbeat not ready (Attempt {attempt}): {e}")
        time.sleep(delay)
    logger.error(f"[ERROR] ChromaDB not ready after {retries} attempts. Exiting.")
    sys.exit(1)

def connect_chromadb(collection_name: str = COLLECTION_NAME):
    """Connect to the running ChromaDB container."""
    try:
        logger.info(f"Connecting to ChromaDB server at {CHROMA_HOST}:{CHROMA_PORT}...")
        client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
        collection = client.get_or_create_collection(name=collection_name)
        logger.info(f"Connected. Collection '{collection_name}' ready.")
        return client, collection
    except Exception as e:
        logger.error(f"[ERROR] Failed to connect to ChromaDB: {e}")
        sys.exit(1)

