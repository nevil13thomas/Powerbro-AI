# Monty K-Base: Technical Documentation (v1.0)

Welcome to the official technical documentation for **Project Monty K-Base**.

## Overview

Project Monty K-Base is a sophisticated, local question-and-answer (Q&A) system designed to accelerate the development of the MontyOS ERM. It functions as a Retrieval-Augmented Generation (RAG) pipeline that provides developers with fast, accurate, and context-aware answers based on a private knowledge base of project documents.

The system is built as a multi-container application orchestrated by Docker Compose, ensuring a consistent and reproducible environment for all developers.

## Table of Contents

* **Architecture**: Learn about the high-level system design.
    * [System Overview](./architecture/system-overview.md)
    * [Detailed Pipelines](./architecture/detailed-pipelines.md)
* **Developer Guides**: Follow step-by-step instructions.
    * [Getting Started](./guides/getting-started.md)
    * [Ingesting Documents](./guides/ingesting-documents.md)
    * [Running Tests](./guides/running-tests.md)
* **Services**: Read detailed documentation for each microservice.
    * [ChromaDB](./services/chromadb.md)
    * [Ollama](./services/ollama.md)
    * [Preprocessor Service](./services/preprocessor-service.md)
    * [Ingestion Service](./services/ingestion-service.md)
    * [Query Service](./services/query-service.md)
