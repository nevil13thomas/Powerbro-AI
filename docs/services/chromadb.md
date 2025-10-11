# Service: ChromaDB

* **Purpose**: Acts as our specialized vector database. It stores the text chunks and their corresponding numerical embeddings, enabling efficient semantic search.
* **Image**: `chromadb/chroma:0.4.24`. The version is pinned to ensure stability and avoid breaking changes from the `:latest` tag.
* **Configuration**:
    * **Persistence**: Persistence is enabled by mounting a Docker named volume (`chroma_data`) to the container's `/data` directory. The `IS_PERSISTENT` and `PERSIST_DIRECTORY` environment variables are set to ensure the service uses this path correctly.
    * **Healthcheck**: A custom Python-based `healthcheck` is configured to verify that the service is fully operational before dependent services (like the `query_service`) are started. This prevents race conditions during startup.
