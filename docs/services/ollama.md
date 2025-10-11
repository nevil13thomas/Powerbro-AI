# Service: Ollama

* **Purpose**: Serves our local Large Language Model (LLM), Llama 3. It exposes an API to generate text based on prompts.
* **Image**: `ollama/ollama`.
* **Configuration**:
    * A Docker named volume (`ollama_data`) is mounted to `/root/.ollama` to persist downloaded models, so they only need to be downloaded once.
    * A `healthcheck` is configured to ensure the API is responsive before the Query Service starts.
