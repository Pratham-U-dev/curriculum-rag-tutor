# Scripts

Utility and verification scripts for the Curriculum RAG backend.

## How to Run

Run scripts as Python modules from the `backend/` directory so that `app.*` imports resolve correctly:

```bash
cd backend
python -m scripts.<script_name>
```

Make sure your Python virtual environment is activated and dependencies from `backend/requirements.txt` are installed before running.

## Available Scripts

- **Inspect dataset (`inspect_data.py`)**
  Inspects the `data/rag_store` dataset (chunks, counts, etc.):
  ```bash
  python -m scripts.inspect_data
  ```

- **Test BM25 retrieval (`test_bm25.py`)**
  Loads `data/rag_store/chunks.jsonl` and runs sample queries against `BM25Retriever`:
  ```bash
  python -m scripts.test_bm25
  ```
