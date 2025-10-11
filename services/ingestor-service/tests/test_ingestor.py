# tests/test_ingestor.py
# This test file is not complete. Skipping this step as per CTO's request.
import logging
import pytest
from unittest.mock import patch, MagicMock
import sys
import os
import time

# Add parent directory (/app) to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import procedural functions from ingestor.py
from ingestor import main, chunk_text, compute_file_hash

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Sample files and content for testing
SAMPLE_FILES = [
    "F-STAGE 1 - Sales Activities.txt",
    "F-STAGE 2 - Welcome & Account Activation.txt"
]

SAMPLE_TEXTS = {
    "F-STAGE 1 - Sales Activities.txt": "This is the first file. It has some text for testing.",
    "F-STAGE 2 - Welcome & Account Activation.txt": "Second file here. Testing chunking."
}

# ---------------- Fixtures ---------------- #

@pytest.fixture
def mock_chromadb_client():
    """Fixture to mock ChromaDB client and collection."""
    mock_client = MagicMock()
    mock_collection = MagicMock()
    mock_client.get_or_create_collection.return_value = mock_collection
    return mock_client, mock_collection

# ---------------- Tests ---------------- #

def test_chunk_text_splits_correctly():
    """Test that chunk_text splits sentences correctly."""
    text = "Hello world. This is a test of chunking."
    chunks = chunk_text(text, max_length=10)
    logger.info(f"Chunks created: {chunks}")
    assert len(chunks) > 0
    assert all(isinstance(c, str) for c in chunks)

# ---------------- Main ingestion test ---------------- #

@patch("builtins.open", create=True)
@patch("utils.helpers.read_state_file", return_value=set())
@patch("utils.helpers.os.listdir")
@patch("utils.helpers.os.path.exists", return_value=True)
@patch("utils.embedding.SentenceTransformer")
@patch("utils.connection.connect_chromadb")
def test_main_runs(
    mock_connect_chroma, mock_model_class, mock_path_exists,
    mock_listdir, mock_read_state, mock_open, mock_chromadb_client
):
    """
    Full test of main ingestion function without touching the filesystem or real ChromaDB.
    """

    # Use the fixture
    mock_client, mock_collection = mock_chromadb_client

    # Mock directory contents
    mock_listdir.return_value = list(SAMPLE_TEXTS.keys())

    # Mock file reading
    def mock_file_open(file, mode='r', encoding=None):
        file_name = os.path.basename(file)
        content = SAMPLE_TEXTS.get(file_name, "")
        file_obj = MagicMock()
        file_obj.read.return_value = content
        file_obj.__enter__.return_value = file_obj
        return file_obj

    mock_open.side_effect = mock_file_open

    # Mock embedding model
    mock_model = MagicMock()
    mock_model.encode.return_value = [[0.1] * 5] * len(SAMPLE_FILES)
    mock_model_class.return_value = mock_model

    # Mock ChromaDB connection
    mock_connect_chroma.return_value = (mock_client, mock_collection)

    # Run main() and catch sys.exit() gracefully
    try:
        main()
    except SystemExit:
        pass

    # Ensure directory listing and file reading were called
    mock_listdir.assert_called_once()
    assert mock_open.call_count == len(SAMPLE_FILES)

    # Ensure embedding model was called
    mock_model.encode.assert_called()

    # Ensure ChromaDB connection was called
    mock_connect_chroma.assert_called()
    mock_client.get_or_create_collection.assert_called()

# ---------------- compute_file_hash test ---------------- #

def test_compute_file_hash_returns_string():
    """Test that compute_file_hash returns a string."""
    with patch("builtins.open", create=True) as mock_open_file:
        mock_file = MagicMock()
        mock_file.read.side_effect = [b"data", b""]
        mock_file.__enter__.return_value = mock_file
        mock_open_file.return_value = mock_file

        result = compute_file_hash("fake_path.txt")
        assert isinstance(result, str)
        assert len(result) > 0

