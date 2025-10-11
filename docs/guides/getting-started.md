# Getting Started Guide

To run this project locally, you need **Docker** and **Docker Compose V2** installed.

### 1. Clone the Repository

```bash
git clone <repository-url>
cd MontyK-Base
```

### 2. Place Documents

Place the PDF documents you want to ingest into the `data/source_docs/` directory. The ingestion script is configured to read from this location.

### 3. Build and Start Services

This command will build the custom service images and start all containers defined in the `docker-compose.yml` file.

```bash
docker compose up -d --build
```

### 4. Download the LLM Model

The first time you run the stack, you must pull the LLM. This is a one-time setup step as the model will be stored in a persistent volume. The `query_service` is configured to use `llama3`.

```bash
docker compose exec ollama ollama pull llama3
```

Your environment is now fully running and ready for use.
