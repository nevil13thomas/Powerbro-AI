#!/usr/bin/env bash
set -euo pipefail

echo "📥 Starting MontyK-Base Ingestor Service..."
python ingestor.py

echo "⚠️ Container will remain running for testing purposes."

# Keep container alive for testing and debugging
tail -f /dev/null
