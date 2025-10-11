# Use Python 3.11 slim
FROM python:3.11-slim

WORKDIR /app

# Copy requirements first
COPY requirements.txt .

# Enable apt-get non-interactive
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
        poppler-utils \
        ocrmypdf \
        tesseract-ocr \
        dos2unix \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies including pytest
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install pytest pytest-mock

# Copy preprocessor code
COPY . .

# Fix scripts permissions and line endings
RUN chmod +x ./scripts/*.sh \
    && dos2unix ./scripts/*.sh

# Use entrypoint script to run preprocessing first, then keep container alive
ENTRYPOINT ["./scripts/entrypoint.sh"]
