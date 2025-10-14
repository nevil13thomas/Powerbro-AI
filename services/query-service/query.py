from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
from contextlib import asynccontextmanager
import chromadb
from sentence_transformers import SentenceTransformer
import httpx
import os

# --- CONFIGURATION ---
CHROMA_HOST = "chromadb"
OLLAMA_HOST = "ollama"
COLLECTION_NAME = "monty_k_base"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = "llama3"
TOP_K = 5
LLM_READ_TIMEOUT = 180  # seconds

# --- GLOBAL OBJECTS ---
model = None
chroma_client = None
collection = None
http_client = None

# --- COLLECTION MANAGEMENT ---
def get_or_create_collection(client, name: str):
    try:
        return client.get_collection(name=name)
    except Exception as e:
        print(f"[Query Service] Collection '{name}' not found. Creating it... (Error: {e})")
        return client.create_collection(name=name)

# --- LIFESPAN HANDLER ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    global model, chroma_client, collection, http_client

    print("🚀 Query Service starting up...")
    print(f"Loading embedding model: {EMBEDDING_MODEL}")
    model = SentenceTransformer(EMBEDDING_MODEL)

    print(f"Connecting to ChromaDB at {CHROMA_HOST}:8000")
    chroma_client = chromadb.HttpClient(host=CHROMA_HOST, port=8000)
    collection = get_or_create_collection(chroma_client, COLLECTION_NAME)

    print(f"Setting up HTTP client with timeout {LLM_READ_TIMEOUT}s")
    http_client = httpx.AsyncClient(timeout=httpx.Timeout(
        connect=10.0, read=LLM_READ_TIMEOUT, write=10.0, pool=10.0
    ))

    print("✅ Query Service ready.")
    yield
    print("🛑 Query Service shutting down...")
    await http_client.aclose()

# --- FASTAPI APP SETUP ---
app = FastAPI(
    title="Monty K-Base Query Service",
    description="A service to query the knowledge base and generate concise, hallucination-proof answers.",
    version="1.0.0",
    lifespan=lifespan,
)

# Serve static frontend
frontend_path = os.path.join(os.path.dirname(__file__), "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    return FileResponse(os.path.join(frontend_path, "index.html"))

# --- MODELS ---
class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str

# --- PROMPT TEMPLATE ---
PROMPT_TEMPLATE = """
You are a strict knowledge assistant.

Rules:
- If it is a just a greeting, greet back the user and stop there.
- ONLY use the text provided in the context below.
- Provide a concise, clear answer.
- Do NOT include file names, hashes, or metadata.
- Do NOT make assumptions or use prior knowledge.
- If the answer cannot be found in the context, respond exactly:
"I do not have enough information in my knowledge base to answer that question."

Context:
{context}

Question:
{question}

Answer:
"""

# --- HEALTH CHECK ---
@app.get("/health")
async def health():
    return {"status": "ok"}

# --- QUERY ENDPOINT ---
@app.post("/query", response_model=QueryResponse)
async def query_knowledge_base(request: QueryRequest):
    print(f"📥 Received query: {request.query}")

    # 1️⃣ Embed query
    try:
        query_embedding = model.encode(request.query).tolist()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding generation failed: {e}")

    # 2️⃣ Search ChromaDB
    try:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=TOP_K
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ChromaDB query failed: {e}")

    # 3️⃣ Construct context
    context_str = ""
    if results and results.get("documents") and results["documents"][0]:
        for doc in results["documents"][0]:
            context_str += f"{doc}\n"
    else:
        return {"answer": "I do not have enough information from the provided documents to answer that question."}

    # 4️⃣ Create prompt
    prompt = PROMPT_TEMPLATE.format(context=context_str, question=request.query)

    # 5️⃣ Call LLM
    try:
        response = await http_client.post(
            f"http://{OLLAMA_HOST}:11434/api/generate",
            json={"model": LLM_MODEL, "prompt": prompt, "stream": False},
        )
        response.raise_for_status()
        data = response.json()
        final_answer = data.get("response", "").strip()
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Error connecting to LLM: {e}")
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=500, detail=f"LLM returned HTTP {e.response.status_code}: {e.response.text}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")

    if not final_answer:
        final_answer = "I do not have enough information from the provided documents to answer that question."

    print(f"✅ Final answer from LLM: {final_answer}")
    return {"answer": final_answer}

