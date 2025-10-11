# Preprocessor Service

## Overview

The **Preprocessor Service** is a component of **MontyK-Base** that is responsible for converting PDFs into text files for downstream processing (e.g., embeddings, search, or indexing).

It acts as a wrapper around a bash preprocessing script (`scripts/pdf_to_text.sh`) and provides structured logging to monitor the process.

---

## Architecture

### Responsibilities

* Monitor incoming PDF files.
* Invoke a shell script (`pdf_to_text.sh`) to process PDFs into text.
* Maintain a state file (`processed_files.txt`) to avoid duplicate processing.
* Log success/failure events for debugging.

### Input & Output Folders

* Input (PDFs): data/source_pdf_docs
* Output (Text): data/converted_txt_files
* State File: data/processed_files.txt

### Dependencies

* Python 3.11+
* Bash script for PDF → Text conversion
* Docker Compose for containerization
* Pytest for unit testing

---

## Directory Structure

```bash
preprocessor-service/
├── Dockerfile
├── preprocessor.py
├── requirements.txt
├── scripts
│   ├── entrypoint.sh
│   └── pdf_to_text.sh
└── tests
    └── test_preprocessor.py
```

---

## Core Logic

### Functionality

* The service logs when preprocessing starts.
* Executes the preprocessing script via subprocess.
* Logs success messages on completion.
* Logs error messages if the subprocess fails.

---

## Unit Tests

### Framework

* Tests are written using **Pytest**.
* Progress indicators (`⏳`, `✅`) and short delays are used to make test results more readable in the terminal.
* Tests run inside Docker to ensure the same runtime environment as production.

### Fixtures

* **mock_subprocess_run**: patches `subprocess.run` so the real script is not executed.
* **tmp_files**: creates temporary PDF, TXT, and state file for safe testing.

### Test Cases

1. **test_process_pdfs_calls_subprocess**

   * Ensures `subprocess.run` is invoked with the correct script path.
   * Uses monkeypatching to dynamically set paths.
   * Prints readable progress messages.

2. **test_logging_messages**

   * Verifies logging output.
   * Confirms that the service logs both the "start" and "completed successfully" messages.

---

## Running Tests

### Inside Docker

Run the tests with:

```bash
docker compose exec preprocessor_service pytest -s
```

The `-s` flag ensures that print statements (progress indicators) are shown in the terminal.

### Example Output

⏳ Running test_process_pdfs_calls_subprocess...
✅ Passed test_process_pdfs_calls_subprocess

⏳ Running test_logging_messages...
✅ Passed test_logging_messages

---

## Logging

The service uses Python’s logging module.

* **INFO logs**: indicate when preprocessing starts and completes successfully.
* **ERROR logs**: indicate subprocess failures.

Example log messages:

* Starting PDF preprocessing via bash script
* PDF preprocessing completed successfully
* Preprocessing script failed

---

## Scripts

### **pdf_to_text.sh**

* Loops through all PDFs in `data/source_pdf_docs/`.
* Extracts text with `pdftotext`.
* Falls back to OCR (`ocrmypdf` + `pdftotext`) if no embedded text is found.
* Skips already-processed files by checking `processed_files.txt`.
* Saves output into `data/converted_txt_files/` with the same filename but `.txt` extension.
* Updates the state file after each successful conversion.

### **entrypoint.sh**

* Runs the `preprocessor.py` driver.
* Prints a message indicating the container will remain alive.
* Keeps the container running via `tail -f /dev/null` for debugging and testing.

---

## Workflow

1. Place PDFs in:
```
   data/source_pdf_docs/
```
2. Run the service (docker compose up -d --build).
3. For each new PDF:
   * If not already in `processed_files.txt`, extract text.
   * Save as `.txt` in `data/converted_txt_files/`.
   * Append the filename to `processed_files.txt`.
4. On restart, previously processed files are skipped automatically.

---

## Running the Service

### Start with Docker Compose

```bash
docker compose up -d --build preprocessor_service
```

### View Logs

```bash
docker logs monty-k-base-preprocessor
```

### Re-run for New PDFs

Simply place new PDFs in `data/source_pdf_docs/` and restart:

```bash
docker compose up -d
```

---

## Summary

The Preprocessor Service provides an **idempotent, testable pipeline** for converting PDFs → text.
It is the **first stage** of MontyK-Base, preparing documents for ingestion into **ChromaDB** and subsequent querying via Ollama.
