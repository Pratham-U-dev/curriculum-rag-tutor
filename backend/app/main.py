import json
import time
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.query import CurriculumRAGPipeline


app = FastAPI(title="Curriculum RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FIGURES_DIR = Path(__file__).resolve().parents[2] / "data" / "rag_store" / "figure_specs"
if FIGURES_DIR.exists():
    app.mount("/figures", StaticFiles(directory=str(FIGURES_DIR)), name="figures")

pipeline = None


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    session_id: str = "default"
    intent: str | None = None


@app.on_event("startup")
def startup_event():
    global pipeline
    pipeline = CurriculumRAGPipeline()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/graph")
def get_graph():
    graph_path = Path(__file__).resolve().parents[2] / "data" / "rag_store" / "graph.json"
    if not graph_path.exists():
        raise HTTPException(status_code=404, detail="graph.json not found")
    with open(graph_path, "r", encoding="utf-8") as file:
        return json.load(file)


@app.post("/query")
def run_query(request: QueryRequest):
    if pipeline is None:
        raise HTTPException(status_code=503, detail="Pipeline is still initializing.")

    t0 = time.time()
    print(f"[QUERY] Received: {request.query!r} (top_k={request.top_k})")
    try:
        result = pipeline.query(
            request.query,
            top_k=request.top_k,
            session_id=request.session_id,
            intent=request.intent,
        )
    except Exception as exc:
        print(f"[QUERY ERROR] {exc}")
        raise HTTPException(status_code=500, detail=str(exc))

    elapsed = round(time.time() - t0, 3)
    chunk_ids = [c.get("chunk_id") for c in result.get("chunks", [])]
    concept_ids = [c["concept"]["id"] for c in result.get("concepts", [])]
    print(f"[QUERY] Done in {elapsed}s | chunks={chunk_ids} | concepts={concept_ids}")
    return result
