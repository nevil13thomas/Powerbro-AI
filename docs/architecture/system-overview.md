# System Architecture Overview

The architecture follows a **Service-Oriented** model and implements the **Command Query Responsibility Segregation (CQRS)** pattern. It is composed of two main workflows: an offline **Ingestion Pipeline** to process and store documents, and a real-time **Retrieval Pipeline** to answer user queries.

![Monty K-Base Architecture](../Diagrams/Monty%20K-Base%20Architecture.drawio.png)
