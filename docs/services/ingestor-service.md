# Ingestor Service

## Overview

The **Ingestor Service** is a component of **MontyK-Base** responsible for ingesting preprocessed text files into **ChromaDB**. It creates embeddings using a SentenceTransformer model and stores them in ChromaDB collections for downstream semantic search and retrieval.

The service ensures reliability with retry logic, structured logging, file state tracking, and safe upserts.

---

## Architecture

### Responsibilities

* Monitor converted text files (`data/converted_txt_files`).
* Chunk text into manageable pieces for embeddings.
* Compute file hashes for uniqueness tracking.
* Create embeddings using `SentenceTransformer`.
* Upsert embeddings into **ChromaDB** collections.
* Maintain a state file (`processed_files.txt`) to prevent re-ingestion.
* Log ingestion progress, warnings, and errors.

### Input & Output Folders

* Input (Text): `data/converted_txt_files`
* State File: `data/processed_files.txt`
* Target DB: ChromaDB collection (`monty_k_base`)

### Dependencies

* Python 3.11+
* SentenceTransformers for embeddings
* ChromaDB client
* Docker Compose for containerization
* Pytest for unit testing

---

## Directory Structure

```bash
ingestor-service/
├── Dockerfile
├── config.py
├── ingestor.py
├── requirements.txt
├── scripts
│   └── entrypoint.sh
├── tests
│   └── test_ingestor.py
└── verify_db.py
```

---

## Core Logic

### Functionality

* Verifies `data/converted_txt_files` exists.
* Reads unprocessed `.txt` files.
* Splits files into chunks (default: 500 characters).
* Generates SHA256 file hashes for deduplication.
* Creates embeddings with `SentenceTransformer`.
* Connects to **ChromaDB** with retry/wait logic.
* Safely upserts batches of embeddings.
* Updates the state file once a file has been successfully ingested.
* Logs ingestion completion and collection item counts.

### Reliability Features

* **Retry logic** for ChromaDB connection and upserts.
* **Exponential backoff** during retries.
* **Error handling** with detailed logging.
* **State tracking** to prevent duplicate ingestion.

---

## Unit Tests

### Framework

* Tests are written using **Pytest**.
* Progress indicators (`⏳`, `✅`) and print statements are included for readability.
* Tests run inside Docker for consistency with production.

### Fixtures

* **mock_chromadb**: patches ChromaDB client to avoid real DB calls.
* **tmp_txt_files**: creates temporary `.txt` files and state file for isolated testing.

### Test Cases

1. **test_chunk_text**

   * Verifies long text is split into correct-sized chunks.

2. **test_file_hash_computation**

   * Confirms SHA256 hash is computed correctly for sample files.

3. **test_safe_upsert_retries**

   * Ensures retries occur on failure and succeed with recovery.

4. **test_state_file_tracking**

   * Confirms already ingested files are skipped.

---

## Running Tests

### Inside Docker

Run tests with:

```bash
docker compose exec ingestor_service pytest -s
```

The `-s` flag ensures print/log statements are displayed.

### Example Output

⏳ Running test_chunk_text_splits_correctly....
✅ Passed test_chunk_text_splits_correctly.
.
⏳ Running Mock ChromaDB client and collection....
✅ Passed Mock ChromaDB client and collection.

---

## Logging

The service uses Python’s `logging` module.

* **INFO logs**: ingestion steps, successful connections, chunk creation.
* **WARN logs**: empty files, skipped chunks, retry attempts.
* **ERROR logs**: failures in file reading, hashing, embeddings, or DB upserts.
* **CRITICAL logs**: unhandled exceptions causing shutdown.

Example log messages:

* [INFO] Connected to ChromaDB. Collection `monty_k_base` ready.
* [WARN] No chunks created for `empty.txt`. Skipping.
* [ERROR] Failed to create embeddings for batch.
* [CRITICAL] Unhandled exception in ingestion.

---

## Scripts

### **entrypoint.sh**

* Runs the `ingestor.py` driver.
* Prints message to keep container alive for debugging.
* Uses `tail -f /dev/null` to ensure container does not exit immediately.

---

## Workflow

1. Ensure text files exist in:
```
   data/converted_txt_files/
```
2. Run the service (docker compose up -d --build).
3. For each new text file:
   * Read contents and chunk into segments.
   * Generate embeddings.
   * Upsert into ChromaDB collection.
   * Update `processed_files.txt`.
4. On restart, already ingested files are skipped automatically.

---

## Running the Service

### Start with Docker Compose

```bash
docker compose up -d --build ingestor_service
```

### View Logs

```bash
docker logs monty-k-base-ingestor
```

### Re-run for New Files

If there are new `.txt` files in `data/converted_txt_files/`, then run:

```bash
docker compose up -d
```
### Verify database upsert using verify_db.py

Run the following command to verify the collection:
```bash
docker compose exec ingestor_service python3 verify_db.py
```

---

## Summary

The Ingestor Service provides a **robust, testable pipeline** for embedding and storing text data in **ChromaDB**. It is the **second stage** of MontyK-Base, following preprocessing, and ensures documents are semantically searchable and retrievable for downstream applications.
