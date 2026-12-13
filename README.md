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
curriculum-rag-tutor/
├── .gitignore
├── README.md
├── backend/
│   ├── app/
│   │   ├── embeddings/
│   │   │   └── gemini_embedder.py
│   │   ├── knowledge_graph/
│   │   │   └── graph_retrieval.py
│   │   ├── learner/
│   │   │   └── learner_state.py
│   │   ├── main.py
│   │   ├── query.py
│   │   ├── rag/
│   │   │   ├── grounding.py
│   │   │   └── rag_core.py
│   │   └── retrieval/
│   │       ├── __pycache__/
│   │       │   └── bm25.cpython-311.pyc
│   │       ├── bm25.py
│   │       ├── dense.py
│   │       └── hybrid.py
│   ├── concept_context.txt
│   ├── prompt_sent_to_llm.txt
│   ├── requirements.txt
│   ├── scripts/
│   │   ├── README.md
│   │   ├── __pycache__/
│   │   │   └── test_bm25.cpython-311.pyc
│   │   ├── build_dense_index.py
│   │   ├── inspect_data.py
│   │   ├── test_bm25.py
│   │   ├── test_dense.py
│   │   ├── test_hybrid.py
│   │   └── test_knowledge-graph.py
│   └── tests/
│       ├── README.md
│       └── eval_rag.py
├── data/
│   ├── curriculum_knowledge_graph_and_retrieval_architecture.md
│   ├── index/
│   │   ├── embedding_checkpoint.npz
│   │   ├── embeddings.npy
│   │   └── metadata.json
│   └── rag_store/
│       ├── chunks.jsonl
│       ├── concept_figures.json
│       ├── concepts.json
│       ├── figure_specs/
│       │   ├── jemh104__discriminant_nature_of_roots.preview.gif
│       │   ├── jemh104__discriminant_nature_of_roots.scene.json
│       │   ├── jemh104__forming_quadratic_equations.preview.gif
│       │   ├── jemh104__forming_quadratic_equations.scene.json
│       │   ├── jemh104__identifying_quadratic_equations.preview.gif
│       │   ├── jemh104__identifying_quadratic_equations.scene.json
│       │   ├── jemh104__quadratic_equation_definition.preview.gif
│       │   ├── jemh104__quadratic_equation_definition.scene.json
│       │   ├── jemh104__quadratic_formula.preview.gif
│       │   ├── jemh104__quadratic_formula.scene.json
│       │   ├── jemh104__roots_of_quadratic_equation.preview.gif
│       │   ├── jemh104__roots_of_quadratic_equation.scene.json
│       │   ├── jemh104__solving_by_factorization.preview.gif
│       │   ├── jemh104__solving_by_factorization.scene.json
│       │   ├── jemh104__solving_real_world_problems.preview.gif
│       │   ├── jemh104__solving_real_world_problems.scene.json
│       │   └── jemh107__distance_formula.json
│       ├── formula_links.json
│       ├── graph.json
│       └── meta.json
└── frontend/
    ├── graph.html
    └── index.html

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
- [x] **Context Assembly & Grounding** (`backend/app/rag/grounding.py`) — *Learn: Building a `GroundedManifest` and handling insufficient evidence*
- [x] **LLM Generation** (`backend/app/rag/rag_core.py`) — *Learn: Prompt engineering with `gemini-2.5-flash` and citation grounding*

### Phase 5: Pedagogical & Educational Intelligence
- [x] **Learner State & ZPD Tracking** (`backend/app/learner/learner_state.py`) — *Learn: Zone of Proximal Development (ZPD) personalization, adaptive hints, and misconception detection*
- [X] **Response Validation** — *Learn: Hallucination checks and pedagogical alignment*

### Phase 6: API, UI & Evaluation
- [X] **Backend API** (`backend/app/main.py`) — *Expose retrieval and tutoring pipeline via FastAPI*
- [X] **Frontend Interface** (`frontend/`) — *Interactive tutoring UI with step-by-step animation beat rendering*
- [X] **RAG Evaluation** (`tests/`) — *Measure retrieval & generation quality using Precision@K, Recall@K, MRR, and Groundedness*
