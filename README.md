# Project Powerbro-AI

A sophisticated, local question-and-answer (Q&A) system designed to query based on local knowledge base. This project functions as a Retrieval-Augmented Generation (RAG) pipeline, providing developers with fast and accurate answers based on a private knowledge base of project documents.

-----

## Architecture

The system uses a Service-Oriented Architecture with a clear separation between the offline **Ingestion Pipeline** and the real-time **Retrieval Pipeline**.

For a detailed breakdown, please see the Architecture Documentation.

-----

## Getting Started

You'll need **Docker** and **Docker Compose V2** installed to run this project.

### 1\. Clone the Repository

```bash
git clone <repository-url>
cd Powerbro-AI
```

### 2\. Place Documents

Place the PDF documents you want to ingest into the **`data/source_docs/`** directory.

### 3\. Build and Start Services

This command builds the custom service images and starts all containers.

```bash
docker compose up -d --build
```

### 4\. Download the LLM Model

This is a one-time setup step to download the required language model (`llama3`).

```bash
docker compose exec ollama ollama pull llama3
```

Your environment is now fully running and ready for use.

-----

## Usage

### Ingesting Documents

To process the documents in `data/source_docs/` and load them into the knowledge base, run the ingestion script:

```bash
docker compose exec ingestion_service python ingest.py
```

### Querying the Knowledge Base

To ask a question, send a POST request to the `query_service` on port `8083`:

```bash
curl -X POST "http://localhost:8083/query" \
-H "Content-Type: application/json" \
-d '{"query": "Your question here?"}'
```

-----

## Running Tests 🧪

Unit tests are co-located with the service they are testing. To run the tests for a specific service, use the `docker compose exec` command:

```bash
# Example for the ingestion_service
docker compose exec ingestion_service pytest
```

```bash
# Example for the query_service
docker compose exec query_service pytest
```

-----

## Full Documentation

For complete, detailed documentation on all services, guides, and architectural decisions, please see our main documentation page.
