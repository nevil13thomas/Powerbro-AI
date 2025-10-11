# Base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app
ENV PYTHONPATH=/app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Copy service code
COPY . .

# Make sure all scripts are executable
RUN chmod +x ingestor.py \
    && chmod +x scripts/entrypoint.sh

# Use entrypoint script as default
ENTRYPOINT ["./scripts/entrypoint.sh"]
