# This test file is not complete. Skipping this step as per CTO's request.
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock, AsyncMock
import numpy as np
import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_query_endpoint_success(client):
    with patch("main.model") as mock_model, \
         patch("main.collection") as mock_collection, \
         patch("main.http_client", new_callable=AsyncMock) as mock_http_client:

        # Mock embedding model
        mock_model.encode.return_value = np.array([[0.1]*384])

        # Mock Chroma collection (sync)
        mock_collection.query = Mock(
            return_value={
                "documents": [["This is a retrieved chunk."]],
                "metadatas": [[{"filename": "test.pdf", "page_number": 1}]]
            }
        )

        # Mock LLM HTTP call
        mock_ollama_response = Mock()
        mock_ollama_response.raise_for_status = Mock()
        mock_ollama_response.json = Mock(return_value={"response": "This is a mock LLM answer."})

        mock_http_client.post = AsyncMock(return_value=mock_ollama_response)

        # Call the endpoint
        response = client.post("/query", json={"query": "What is a test?"})

        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["answer"] == "This is a mock LLM answer."
        assert len(data["source_chunks"]) == 1
        assert data["source_chunks"][0]["content"] == "This is a retrieved chunk."
