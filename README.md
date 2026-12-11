# Curriculum RAG

## Quick Start

### 1. Set Up Python Environment
From the project root:
```bash
cd backend
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
pip install fastapi uvicorn
```

### 2. Configure API Key
Create `backend/.env` and add your Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Start the Backend Server
From `backend/`:
```bash
uvicorn app.main:app --reload
```
The API will be available at `http://127.0.0.1:8000` (health check: `GET /health`, query endpoint: `POST /query`).

### 4. Open the Frontend
Open `frontend/index.html` directly in your browser, type a Class 10 Mathematics question (e.g. `"What is the quadratic formula?"`), and click **Search**.

---

## folder structure
```
curriculum-rag/
│
├── data/
│   └── rag_store/
│       ├── chunks.jsonl
│       ├── concepts.json
│       ├── concept_figures.json
│       ├── formula_links.json
│       ├── graph.json
│       ├── meta.json
│       └── figure_specs/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── retrieval/
│   │   │   ├── bm25.py
│   │   │   ├── dense.py
│   │   │   ├── hybrid.py
│   │   │   └── reranker.py
│   │   │
│   │   ├── knowledge_graph/
│   │   │   └── graph_retrieval.py
│   │   │
│   │   ├── rag/
│   │   │   ├── rag_core.py
│   │   │   └── grounding.py
│   │   │
│   │   ├── learner/
│   │   │   └── learner_state.py
│   │   │
│   │   └── query.py
│   │
│   ├── scripts/
│   │   └── inspect_data.py
│   │
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│
├── .gitignore
│
└── README.md
```

##  Development & Learning Roadmap

### Phase 1: Dataset Exploration & Schema Understanding
- [x] Set up project structure (`curriculum-rag/`) and Python virtual environment
- [x] Inspect `chunks.jsonl` (1,017 chunks), `concepts.json` (108 concepts), and `meta.json`
- [x] Explore Knowledge Graph structure (`graph.json` — 3,562 nodes & 2,617 edges)

### Phase 2: Core Retrieval Engine
- [x] **BM25 Keyword Retrieval** (`backend/app/retrieval/bm25.py`) — *Learned: Tokenization, inverted indexes, TF-IDF & BM25 scoring*
- [X] **Dense Semantic Retrieval** (`backend/app/retrieval/dense.py`) — *Learn: Embeddings (`gemini-embedding-001`), vector stores & cosine similarity*

### Phase 3: Hybrid Search & Knowledge Graph Traversal
- [X] **Hybrid Retrieval** (`backend/app/retrieval/hybrid.py`) — *Learn: Score normalization & Reciprocal Rank Fusion (RRF)*
- [x] **Graph-Based Retrieval** (`backend/app/knowledge_graph/graph_retrieval.py`) — *Learn: Traversing `prerequisite_of`, `has_misconception`, `has_formula`, and `illustrated_by` edges*
<!-- - [ ] **Reranking** (`backend/app/retrieval/reranker.py`) — *Optional: Add later if Hybrid RRF + Graph retrieval needs cross-encoder/LLM reranking* -->

### Phase 4: Grounded RAG Generation
- [ ] **Context Assembly & Grounding** (`backend/app/rag/grounding.py`) — *Learn: Building a `GroundedManifest` and handling insufficient evidence*
- [ ] **LLM Generation** (`backend/app/rag/rag_core.py`) — *Learn: Prompt engineering with `gemini-2.5-flash` and citation grounding*

### Phase 5: Pedagogical & Educational Intelligence
- [ ] **Learner State & ZPD Tracking** (`backend/app/learner/learner_state.py`) — *Learn: Zone of Proximal Development (ZPD) personalization, adaptive hints, and misconception detection*
- [ ] **Response Validation** — *Learn: Hallucination checks and pedagogical alignment*

### Phase 6: API, UI & Evaluation
- [X] **Backend API** (`backend/app/main.py`) — *Expose retrieval and tutoring pipeline via FastAPI*
- [X] **Frontend Interface** (`frontend/`) — *Interactive tutoring UI with step-by-step animation beat rendering*
- [ ] **RAG Evaluation** (`tests/`) — *Measure retrieval & generation quality using Precision@K, Recall@K, MRR, and Groundedness*
