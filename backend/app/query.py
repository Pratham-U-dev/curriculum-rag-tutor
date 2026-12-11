import json
from pathlib import Path
import os
from dotenv import load_dotenv

from app.embeddings.gemini_embedder import GeminiEmbedder
from app.knowledge_graph.graph_retrieval import GraphRetriever
from app.learner.learner_state import LearnerState, detect_intent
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
        self.concept_figures = self._load_concept_figures()
        self.sessions = {}

    def _load_concept_figures(self):
        path = DATA_DIR / "concept_figures.json"
        if not path.exists():
            return {}
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    def _get_figures_for_concepts(self, concept_contexts):
        figures = []
        figure_dir = DATA_DIR / "figure_specs"
        for ctx in concept_contexts:
            cid = ctx.get("concept", {}).get("id")
            if cid and cid in self.concept_figures:
                gif_name = f"{cid}.preview.gif"
                if (figure_dir / gif_name).exists():
                    figures.append({
                        "concept_id": cid,
                        "title": self.concept_figures[cid].get("title", cid),
                        "url": f"http://127.0.0.1:8000/figures/{gif_name}",
                    })
        return figures

    def query(self, question, top_k=5, candidate_k=20, session_id="default", intent=None):
        learner = self.sessions.setdefault(session_id, LearnerState(session_id=session_id))
        detected_intent = intent or detect_intent(question)

        chunks = self.hybrid.search(
            question,
            top_k=top_k,
            candidate_k=candidate_k,
        )
        concept_contexts = self.graph.expand_from_chunks(chunks, max_concepts=5)
        concept_ids = [c["concept"]["id"] for c in concept_contexts]

        learner.update(concept_ids, detected_intent)
        zpd_min, zpd_max = learner.get_zpd_range(concept_ids)
        guidance = (
            f"Intent: {detected_intent} | Target ZPD difficulty: {zpd_min}-{zpd_max}/10. "
            + (
                "Explain simply using prerequisites and address common misconceptions."
                if detected_intent == "doubt"
                else "Provide a clear step-by-step worked example."
                if detected_intent == "example"
                else "Go deeper into derivations, proofs, or next concepts."
                if detected_intent == "deeper"
                else "Give a clear, balanced explanation."
            )
        )

        manifest = build_grounded_manifest(
            question,
            chunks,
            concept_contexts,
            pedagogical_guidance=guidance,
            history=learner.history,
        )
        generation = self.generator.generate(manifest)
        learner.add_turn("student", question)
        learner.add_turn("tutor", generation["answer"])

        figures = self._get_figures_for_concepts(concept_contexts)

        return {
            "query": question,
            "intent": detected_intent,
            "zpd_range": [zpd_min, zpd_max],
            "answer": generation["answer"],
            "citations": generation["citations"],
            "grounded": generation["grounded"],
            "figures": figures,
            "chunks": chunks,
            "concepts": concept_contexts,
        }
