#!/usr/bin/env bash
set -euo pipefail

python preprocessor.py
echo "⚠️ Container will remain running for testing purposes."

# Keep container alive
tail -f /dev/null
