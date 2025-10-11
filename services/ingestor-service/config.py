import os

# ---------------- CONFIGURATION ---------------- #

# Root folder relative to this file (2 levels up to the repo root)
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "././"))

# Use root-level data folder
DATA_DIR = os.path.join(ROOT_DIR, "data")

CONVERTED_TXT_DIR = os.path.join(DATA_DIR, "converted_txt_files")
STATE_FILE = os.path.join(DATA_DIR, "processed_files.txt")

CHROMA_HOST = "chromadb"
CHROMA_PORT = 8000
COLLECTION_NAME = "monty_k_base"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
BATCH_SIZE = 32
RETRIES = 3

