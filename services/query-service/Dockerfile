# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

# Use a cache mount to speed up pip installs on subsequent builds
RUN --mount=type=cache,target=/root/.cache/pip pip install -r requirements.txt

COPY . .

EXPOSE 8080

CMD ["uvicorn", "query:app", "--host", "0.0.0.0", "--port", "8080", "--reload"]
