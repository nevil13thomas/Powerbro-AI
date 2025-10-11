import pytest
import subprocess
from pathlib import Path
import logging
import sys
import os
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from preprocessor import process_pdfs, SCRIPT_PATH

@pytest.fixture
def mock_subprocess_run(mocker):
    """Mock subprocess.run so the bash script doesn't actually execute."""
    return mocker.patch("preprocessor.subprocess.run")

@pytest.fixture
def tmp_files(tmp_path):
    """Setup temporary directories and files for testing."""
    pdf_dir = tmp_path / "pdfs"
    txt_dir = tmp_path / "txts"
    state_file = tmp_path / "processed_files.txt"

    pdf_dir.mkdir()
    txt_dir.mkdir()
    state_file.touch()

    # create a dummy PDF file
    dummy_pdf = pdf_dir / "dummy.pdf"
    dummy_pdf.write_text("dummy content")
    return pdf_dir, txt_dir, state_file, dummy_pdf

def test_process_pdfs_calls_subprocess(mock_subprocess_run, tmp_files, monkeypatch):
    test_name = "test_process_pdfs_calls_subprocess"
    print(f"\n⏳ Running {test_name}...")
    time.sleep(1)

    pdf_dir, txt_dir, state_file, dummy_pdf = tmp_files

    # Patch the paths in preprocessor.py dynamically
    monkeypatch.setattr("preprocessor.BASE_DIR", tmp_files[0].parent)
    monkeypatch.setattr("preprocessor.SCRIPT_PATH", SCRIPT_PATH)  # keep same

    process_pdfs()

    mock_subprocess_run.assert_called_once()
    args_passed = mock_subprocess_run.call_args[0][0]
    assert str(SCRIPT_PATH) in args_passed[0]

    print(f"✅ Passed {test_name}")

def test_logging_messages(mock_subprocess_run, caplog):
    test_name = "test_logging_messages"
    print(f"\n⏳ Running {test_name}...")
    time.sleep(1)

    mock_subprocess_run.return_value = subprocess.CompletedProcess(args=[], returncode=0)
    with caplog.at_level(logging.INFO):
        process_pdfs()
        assert "Starting PDF preprocessor service via bash script" in caplog.text
        assert "completed successfully" in caplog.text

    print(f"✅ Passed {test_name}")
