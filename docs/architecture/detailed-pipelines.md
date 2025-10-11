# Detailed Pipelines

## The Ingestion Pipeline (Write Path)

This offline workflow is responsible for building the knowledge base.
1.  **Document Source**: Raw PDF files are placed in the `data/source_docs` directory.
2.  **Ingestion Script**: The `ingest.py` script is manually executed inside the `ingestion_service` container.
3.  **Pre-processing**: The script uses `PyMuPDF` to reconstruct semantically complete paragraphs and headings from each document.
4.  **Embedding**: The clean text chunks are passed to a `SentenceTransformer` model to be converted into vector embeddings.
5.  **Storage**: The chunks, their embeddings, and associated metadata are upserted into the `ChromaDB` vector store.

## The Retrieval Pipeline (Read Path)

This real-time workflow is responsible for answering user questions.
1.  **User Query**: A user sends a question to the `query_service` API endpoint.
2.  **Query Embedding**: The service uses the same `SentenceTransformer` model to convert the question into a vector embedding.
3.  **Search**: The service performs a vector search in ChromaDB to find the most semantically relevant text chunks.
4.  **Prompt Augmentation**: The retrieved chunks are formatted and injected as context into a prompt template along with the original question.
5.  **Generation**: The augmented prompt is sent to the `Ollama` service, which uses an LLM to generate a final, grounded answer.
