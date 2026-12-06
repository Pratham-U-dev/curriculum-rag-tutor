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
