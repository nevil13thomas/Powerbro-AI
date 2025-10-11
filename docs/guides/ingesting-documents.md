# Guide: Ingesting Documents

The ingestion process is handled by the `ingestion_service`. This is a one-off script that you run whenever you want to add or update documents in the knowledge base.

-----

### 1. Place Documents

Ensure the PDF files you wish to ingest are located in the **`data/source_docs/`** directory. The ingestion script is configured to read from this location.

-----

### 2. Run the Ingestion Script

Execute the **`ingest.py`** script inside the running `ingestion_service` container.

```bash
docker compose exec ingestion_service python ingest.py
```

You will see live progress in your terminal as the script processes the files, creates embeddings, and stores them.

-----

### 3. Verify the Ingestion

You can verify that the documents were ingested correctly by running the **`verify_db.py`** script.

```bash
docker compose exec ingestion_service python verify_db.py
```

This will print the total number of chunks stored in the ChromaDB collection.
