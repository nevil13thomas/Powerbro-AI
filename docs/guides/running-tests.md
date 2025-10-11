# Guide: Running Tests

Unit tests are co-located with the service they are testing, ensuring our architecture remains modular. The test environment is configured via the `PYTHONPATH` environment variable in the `docker-compose.yml` file, which allows `pytest` to discover the application modules correctly.

-----

### Running the Test Suite

To run the tests for a specific service, use the `docker compose exec` command to execute `pytest` inside the relevant running container. `pytest` is included as a dependency in the `requirements.txt` file for each service with tests.

**Example for the `ingestion_service`:**

```bash
docker compose exec ingestion_service pytest
```

**Example for the `query_service`:**

```bash
docker compose exec query_service pytest
```

The output for a successful run will show the number of tests collected and their status (e.g., `3 passed`).
