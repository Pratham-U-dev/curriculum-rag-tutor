import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.query import CurriculumRAGPipeline


app = FastAPI(title="Curriculum RAG API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = None


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5


@app.on_event("startup")
def startup_event():
    global pipeline
    pipeline = CurriculumRAGPipeline()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query")
def run_query(request: QueryRequest):
    if pipeline is None:
        raise HTTPException(status_code=503, detail="Pipeline is still initializing.")

    t0 = time.time()
    print(f"[QUERY] Received: {request.query!r} (top_k={request.top_k})")
    try:
        result = pipeline.query(request.query, top_k=request.top_k)
    except Exception as exc:
        print(f"[QUERY ERROR] {exc}")
        raise HTTPException(status_code=500, detail=str(exc))

    elapsed = round(time.time() - t0, 3)
    chunk_ids = [c.get("chunk_id") for c in result.get("chunks", [])]
    concept_ids = [c["concept"]["id"] for c in result.get("concepts", [])]
    print(f"[QUERY] Done in {elapsed}s | chunks={chunk_ids} | concepts={concept_ids}")
    return result
