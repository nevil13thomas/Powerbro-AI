# Query Service

## Overview

The **Query Service** is a component of **MontyK-Base** responsible for querying the knowledge base stored in **ChromaDB** and generating concise, hallucination-proof answers using a local LLM. It exposes a FastAPI HTTP interface for both backend queries and a lightweight frontend interface for interactive use.

The service ensures reliability through proper lifecycle management, error handling, structured logging, and configurable timeouts for embeddings and LLM requests.

---

## Architecture

### Responsibilities

* Serve a frontend dashboard for querying the knowledge base.
* Receive queries via `/query` endpoint.
* Embed user queries using a `SentenceTransformer` model.
* Perform similarity search against **ChromaDB** collections.
* Construct context for the LLM based strictly on retrieved documents.
* Generate concise answers from the local LLM via HTTP API.
* Enforce prompt rules to prevent hallucinations.
* Provide a health check endpoint `/health`.
* Log all query processing steps and errors.

### Input & Output

* Input (User Query): JSON payload with a `query` string.
* Output (Answer): JSON payload with `answer` string.
* Frontend: `frontend/index.html`, served at `/`.
* Static assets: `frontend/css/styles.css`, `frontend/js/script.js`.
* Target DB: ChromaDB collection (`monty_k_base`).

### Dependencies

* Python 3.11+
* FastAPI for API and frontend serving
* Uvicorn as ASGI server
* SentenceTransformers for embeddings
* ChromaDB client
* httpx for asynchronous HTTP calls to the LLM
* Docker Compose for containerization
* Pytest and pytest-asyncio for unit testing which has not been implemented

---

## Directory Structure

```bash
query-service/
├── Dockerfile
├── frontend
│   ├── css
│   │   └── styles.css
│   ├── index.html
│   └── js
│       └── script.js
├── query.py
├── requirements.txt
```

---

## Core Logic

### Functionality

* **Startup/Lifespan**:
  * Load embedding model (`all-MiniLM-L6-v2`) at startup.
  * Connect to ChromaDB at `chromadb:8000`.
  * Get or create `monty_k_base` collection.
  * Initialize asynchronous HTTP client for LLM calls.
  
* **Query Handling**:
  * Embed user query into vector representation.
  * Query ChromaDB collection for top `K` relevant documents.
  * Construct prompt context from retrieved documents only.
  * Send prompt to LLM (`llama3`) over HTTP.
  * Return concise, hallucination-proof answer to client.
  
* **Frontend**:
  * Serve `/` route returning `index.html`.
  * Serve static CSS and JS assets under `/static`.
  * Dynamic chat interface for local queries.

### Reliability Features

* **Error Handling**:
  * Handles embedding failures with HTTP 500 responses.
  * Handles ChromaDB query errors with descriptive messages.
  * Handles LLM network or HTTP errors with retry-safe reporting.
  
* **Strict Context Enforcement**:
  * LLM prompt is designed to ignore all external knowledge.
  * Returns default “I do not have enough information” message if context is missing.
  
* **Lifecycle Management**:
  * Async context manager ensures proper startup and shutdown of model and HTTP client.

---

## Logging

The service uses Python’s built-in `print` statements (can be migrated to `logging` module).

* **INFO logs**: startup steps, model loading, collection creation.
* **WARN logs**: missing or empty query context.
* **ERROR logs**: embedding failures, ChromaDB issues, or LLM request failures.
* **CRITICAL logs**: unhandled exceptions during runtime.

Example messages:

* `[INFO] Connected to ChromaDB. Collection 'monty_k_base' ready.`
* `[INFO] Received query: What is MontyOS?`
* `[ERROR] Embedding generation failed: ...`
* `[ERROR] ChromaDB query failed: ...`
* `[INFO] Final answer from LLM: MontyOS is a comprehensive ERM platform...`

---

## Frontend Workflow

1. Load `/` in a browser.
2. Enter query in the input bar.
3. Click **Send** or press **Enter**.
4. Frontend sends POST request to `/query`.
5. Displays user query in chat window.
6. Shows “thinking” animation while awaiting LLM response.
7. Appends LLM response once returned.

Static assets are served under `/static/css` and `/static/js`.

---

## Running the Service

### Start with Docker Compose

```bash
docker compose up -d --build query_service
```

### Access Frontend

Open a browser to:

```
http://localhost:8080/
```

### Query Endpoint

POST to `/query` with JSON:

```json
{
  "query": "What is flowlogic?"
}
```

Response:

```json
{
  "answer": "Flowlogic is the framework which ..."
}
```

### Health Check

GET `/health`:

```json
{
  "status": "ok"
}
```

### Logs

View runtime logs:

```bash
docker logs monty-k-base-query
```

---

## Summary

The Query Service provides a **robust, testable interface** to query the MontyK-Base knowledge store. It is the **third stage** in the MontyK-Base pipeline, following preprocessing and ingestion. The service ensures answers are **concise, context-driven, and hallucination-free**, supporting both programmatic access and a lightweight interactive frontend.
