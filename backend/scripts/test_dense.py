
import json
import os

from pathlib import Path
from dotenv import load_dotenv

from app.embeddings.gemini_embedder import GeminiEmbedder
from app.retrieval.dense import DenseRetriever


load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "rag_store"
INDEX_DIR = PROJECT_ROOT / "data" / "index"


def load_chunks():

    chunks = []

    with open(
        DATA_DIR / "chunks.jsonl",
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def main():

    chunks = load_chunks()

    embedder = GeminiEmbedder(
        api_key=os.getenv("GEMINI_API_KEY"),
        dimensions=768
    )

    retriever = DenseRetriever(
        chunks=chunks,
        embedder=embedder,
        index_dir=INDEX_DIR
    )

    queries = [
        "What is the discriminant formula?",
        "How do we solve quadratic equations?",
        "What determines the nature of roots?"
    ]

    for query in queries:

        print("\n" + "=" * 60)
        print("QUERY:", query)
        print("=" * 60)

        results = retriever.search(
            query=query,
            top_k=5
        )

        for rank, result in enumerate(results, start=1):

            print(f"\nRank: {rank}")
            print("Chunk:", result["chunk_id"])
            print("Document:", result["doc_id"])
            print("Page:", result["page"])
            print("Similarity:", round(result["score"], 4))
            print("Role:", result["pedagogical_role"])
            print("Text:", result["text"][:400])


if __name__ == "__main__":
    main()
