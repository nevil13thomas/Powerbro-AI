#!/usr/bin/env python3
import subprocess
import logging
from pathlib import Path

# -------------------- Configuration -------------------- #
BASE_DIR = Path("/app")
SCRIPT_PATH = BASE_DIR / "scripts/pdf_to_text.sh"

# -------------------- Logging -------------------- #
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# -------------------- Main Processing -------------------- #
def process_pdfs():
    logging.info("📂 Starting PDF preprocessor service via bash script...")

    if not SCRIPT_PATH.exists():
        logging.error(f"❌ Script not found: {SCRIPT_PATH}")
        return

    SCRIPT_PATH.chmod(0o755)

    try:
        subprocess.run([str(SCRIPT_PATH)], check=True)
        logging.info("✅ Bash preprocessor service completed successfully!")
    except subprocess.CalledProcessError as e:
        logging.error(f"❌ Preprocessing script failed: {e}")

if __name__ == "__main__":
    process_pdfs()
