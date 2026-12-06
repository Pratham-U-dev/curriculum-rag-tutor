
import json
from pathlib import Path

from app.retrieval.bm25 import BM25Retriever


# Locate project dataset
PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHUNKS_PATH = (
    PROJECT_ROOT
    / "data"
    / "rag_store"
    / "chunks.jsonl"
)


def load_chunks():

    chunks = []

    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:

        for line in file:

            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def main():

    print("Loading dataset...")

    chunks = load_chunks()

    print(f"Loaded {len(chunks)} chunks.")

    # Initialize retriever
    retriever = BM25Retriever(chunks)

    # Test query
    query = "What is the discriminant formula?"

    print("\nQuery:", query)

    results = retriever.search(
        query=query,
        top_k=5
    )

    print("\n--- BM25 SEARCH RESULTS ---")

    for rank, result in enumerate(results, start=1):

        print(f"\nRank: {rank}")
        print("Chunk ID:", result["chunk_id"])
        print("Document:", result["doc_id"])
        print("Page:", result["page"])
        print("Score:", round(result["score"], 4))
        print("Role:", result["pedagogical_role"])
        print("Text:", result["text"][:400])


if __name__ == "__main__":
    main()
