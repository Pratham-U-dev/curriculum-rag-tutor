# Curriculum RAG — Formulas & Interview Guide

A complete reference of every mathematical formula and scoring rule used in the Curriculum RAG pipeline, from retrieval through evaluation.

---

## 1. BM25 Keyword Retrieval (`backend/app/retrieval/bm25.py`)

**Okapi BM25** scores how relevant a document $D$ is to a query $Q = \{q_1, q_2, \dots, q_n\}$ by combining **Inverse Document Frequency (IDF)**, **term-frequency saturation**, and **document-length normalization**:

$$\text{BM25}(D, Q) = \sum_{i=1}^{n} \text{IDF}(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

Where:
- $f(q_i, D)$: Number of times query term $q_i$ appears in chunk $D$.
- $|D|$: Length of chunk $D$ (in tokens).
- $\text{avgdl}$: Average chunk length across all 1,017 chunks.
- $k_1$ (typically $1.5$): Controls **term-frequency saturation** (repeating a word 20 times doesn't give 20× the score).
- $b$ (typically $0.75$): Controls **length normalization** (prevents long chunks from dominating just by having more words).

**Inverse Document Frequency (IDF):**

$$\text{IDF}(q_i) = \ln\left(\frac{N - n(q_i) + 0.5}{n(q_i) + 0.5} + 1\right)$$

- $N$: Total number of chunks ($1,017$).
- $n(q_i)$: Number of chunks containing term $q_i$. Rare terms get higher weight.

---

## 2. Dense Semantic Retrieval (`backend/app/retrieval/dense.py`)

Each chunk is pre-embedded into a 768-dimensional vector $\mathbf{d} \in \mathbb{R}^{768}$ (`gemini-embedding-001`, stored in `data/index/embeddings.npy`). At query time, the query is embedded into $\mathbf{q} \in \mathbb{R}^{768}$ and compared using **Cosine Similarity**:

$$\text{cosine\_similarity}(\mathbf{q}, \mathbf{d}) = \frac{\mathbf{q} \cdot \mathbf{d}}{\|\mathbf{q}\| \, \|\mathbf{d}\|} = \frac{\sum_{j=1}^{768} q_j d_j}{\sqrt{\sum_{j=1}^{768} q_j^2} \cdot \sqrt{\sum_{j=1}^{768} d_j^2}}$$

- Range: $[-1, 1]$ (higher = more semantically similar, even if exact keywords differ).
- If vectors are already L2-normalized ($\|\mathbf{q}\| = \|\mathbf{d}\| = 1$), cosine similarity simplifies to the **dot product** $\mathbf{q} \cdot \mathbf{d}$.

---

## 3. Hybrid Retrieval — Reciprocal Rank Fusion (`backend/app/retrieval/hybrid.py`)

BM25 scores (unbounded, e.g. `8.5`) and Dense cosine scores (`[-1, 1]`) are on **different scales**, so we cannot add them directly. **RRF** fuses rankings using only each chunk's **rank position** ($1, 2, 3, \dots$):

$$\text{RRF}(d) = \sum_{s \in \{\text{BM25}, \text{Dense}\}} \frac{1}{k + \text{rank}_s(d)}$$

- $k = 60$ (smoothing constant in `HybridRetriever(rrf_k=60)`).
- $\text{rank}_s(d)$: 1-based rank of chunk $d$ in retriever $s$ (if $d$ is not in the top `candidate_k=20` of retriever $s$, that term is $0$).
- **Why it works:** A chunk ranked high in *both* BM25 and Dense gets two positive contributions and rises to the top.

---

## 4. Knowledge Graph Traversal (`backend/app/knowledge_graph/graph_retrieval.py`)

No numerical formula—uses **hash-map adjacency lists** (`out_edges[source]`, `in_edges[target]`) over `graph.json` (3,562 nodes, 2,617 edges):
- **1-hop expansion:** From retrieved chunks' `concept_ids`, traverses:
  - `prerequisite_of` (incoming = prerequisites, outgoing = unlocks)
  - `has_misconception` (with `why_wrong`, `correct_idea`, and 3-level `hint_chain`)
  - `has_formula`
  - `illustrated_by`
- **2-hop prerequisite chunk fetch (`query.py`):** When `intent == "doubt"`, collects prerequisite `id`s and pulls up to 2 matching chunks from `chunks.jsonl` (preferring `definition` and `bridge_recall`).

---

## 5. Learner State & ZPD (`backend/app/learner/learner_state.py`)

Each student session tracks per-concept mastery $M(c) \in [0.1, 1.0]$ (default $0.5$).

**Mastery Update:**

$$M_{\text{new}}(c) = \text{clamp}\big(M(c) + \Delta,\; 0.1,\; 1.0\big)$$

Where $\Delta$ depends on detected intent:
- `doubt`: $\Delta = -0.15$
- `deeper`: $\Delta = +0.15$
- `explain`: $\Delta = +0.05$
- `example`: $\Delta = 0.00$

**ZPD Difficulty Range (1–10 scale):**

$$\bar{M} = \frac{1}{|C|} \sum_{c \in C} M(c)$$

$$\text{center} = \text{clamp}\big(\text{round}(\bar{M} \times 10),\; 2,\; 9\big)$$

$$\text{ZPD\_range} = \big[\max(1,\; \text{center} - 2),\; \min(10,\; \text{center} + 2)\big]$$

*(Defaults to $[2, 6]$ if no concepts are linked.)*

---

## 6. Grounding & Generation (`backend/app/rag/grounding.py`, `rag_core.py`)

- **Evidence Gate:** `has_sufficient_evidence = True` only if:
  $$\text{len(chunks)} \ge \text{min\_chunks} \quad \text{AND} \quad \text{top\_score} \ge \text{min\_rrf\_score}$$
- **Citation Whitelist:** Extracts all `[chunk_id]` tags from `gemini-2.5-flash`'s output and keeps only those present in the retrieved `evidence_chunks` set.

---

## 7. Evaluation Metrics (`backend/tests/eval_rag.py`)

For a query with top-$K$ retrieved chunks ($K = 5$):

- **Precision@K:**
  $$\text{Precision@K} = \frac{\text{Number of relevant chunks in top-}K}{K}$$

- **Recall@K:**
  $$\text{Recall@K} = \frac{\text{Number of relevant chunks in top-}K}{\text{Total relevant chunks}}$$

- **Mean Reciprocal Rank (MRR):**
  $$\text{MRR} = \frac{1}{Q} \sum_{q=1}^{Q} \frac{1}{\text{rank}_q}$$
  where $\text{rank}_q$ is the position of the **first** relevant chunk for query $q$ ($0$ if none).

- **Groundedness:**
  $$\text{Groundedness} = \frac{\text{Valid citations in answer}}{\text{Total citations in answer}}$$
