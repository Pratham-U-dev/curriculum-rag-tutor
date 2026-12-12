# RAG Evaluation (`tests/`)

Evaluation suite for measuring retrieval and generation quality across the Curriculum RAG pipeline (`BM25 + Dense -> RRF -> Knowledge Graph -> Grounded Generation`).

## How to Run

From the `backend/` directory:

```bash
python -m tests.eval_rag
```

## Metrics Measured

- **Precision@5**: Fraction of the top-5 retrieved chunks whose `concept_ids` match the expected concepts.
- **Recall@5**: Fraction of relevant retrieved chunks captured in the top-5.
- **MRR (Mean Reciprocal Rank)**: `1 / rank` of the first relevant chunk.
- **Groundedness**: Fraction of inline `[chunk_id]` citations in the generated answer that match the retrieved chunks.

## Latest Test Results

| Query | Time | Precision@5 | Recall@5 | MRR | Groundedness |
| :--- | :--- | :--- | :--- | :--- | :--- |
| What is the Fundamental Theorem of Arithmetic? | 2.91s | 1.00 | 1.00 | 1.00 | 1.00 |
| What is the quadratic formula for finding roots? | 1.41s | 0.80 | 1.00 | 1.00 | 1.00 |
| How do you find the distance between two points in coordinate geometry? | 1.44s | 0.80 | 1.00 | 1.00 | 1.00 |
| **Average** | — | **0.867** | **1.000** | **1.000** | **1.000** |
