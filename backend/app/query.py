import json
from pathlib import Path
import os
from dotenv import load_dotenv

from app.embeddings.gemini_embedder import GeminiEmbedder
from app.knowledge_graph.graph_retrieval import GraphRetriever
from app.rag.grounding import build_grounded_manifest
from app.rag.rag_core import RAGGenerator
from app.retrieval.bm25 import BM25Retriever
from app.retrieval.dense import DenseRetriever
from app.retrieval.hybrid import HybridRetriever


load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "rag_store"
INDEX_DIR = PROJECT_ROOT / "data" / "index"


def load_chunks(chunks_path=None):
    path = Path(chunks_path) if chunks_path else DATA_DIR / "chunks.jsonl"
    chunks = []
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))
    return chunks


class CurriculumRAGPipeline:
    """Connects BM25, Dense, Hybrid (RRF), and Knowledge Graph retrieval."""

    def __init__(self):
        self.chunks = load_chunks()
        self.embedder = GeminiEmbedder(api_key=os.getenv("GEMINI_API_KEY"))
        self.bm25 = BM25Retriever(self.chunks)
        self.dense = DenseRetriever(self.chunks, self.embedder, INDEX_DIR)
        self.hybrid = HybridRetriever(self.bm25, self.dense)
        self.graph = GraphRetriever()
        self.generator = RAGGenerator()

    def query(self, question, top_k=5, candidate_k=20):
        chunks = self.hybrid.search(
            question,
            top_k=top_k,
            candidate_k=candidate_k,
        )
        concept_contexts = self.graph.expand_from_chunks(chunks, max_concepts=5)
        manifest = build_grounded_manifest(question, chunks, concept_contexts)
        generation = self.generator.generate(manifest)

        return {
            "query": question,
            "answer": generation["answer"],
            "citations": generation["citations"],
            "grounded": generation["grounded"],
            "chunks": chunks,
            "concepts": concept_contexts,
        }
