
import json
import os

from pathlib import Path
from dotenv import load_dotenv

from app.embeddings.gemini_embedder import GeminiEmbedder


# Load environment variables
load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "rag_store"
INDEX_DIR = PROJECT_ROOT / "data" / "index"

CHUNKS_PATH = DATA_DIR / "chunks.jsonl"


def load_chunks():

    chunks = []

    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:

        for line in file:

            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def main():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found in .env"
        )

    print("Loading dataset...")

    chunks = load_chunks()

    print("Total chunks:", len(chunks))

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    # Initialize embedding model
    embedder = GeminiEmbedder(
        api_key=api_key,
        dimensions=768
    )

    print("\nGenerating document embeddings...")

    embeddings = embedder.embed_documents(
        texts,
        batch_size=50
    )

    # Validate output
    if embeddings.shape != (len(chunks), 768):
        raise ValueError(
            f"Unexpected embedding shape: {embeddings.shape}"
        )

    # Create index directory
    INDEX_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save numerical vectors
    embeddings_path = INDEX_DIR / "embeddings.npy"

    import numpy as np

    np.save(embeddings_path, embeddings)

    # Save metadata to map vectors back to chunks
    metadata = {
        "model": "gemini-embedding-001",
        "dimensions": 768,
        "chunk_ids": [
            chunk["chunk_id"]
            for chunk in chunks
        ]
    }

    metadata_path = INDEX_DIR / "metadata.json"

    with open(metadata_path, "w", encoding="utf-8") as file:

        json.dump(
            metadata,
            file,
            indent=2
        )

    print("\nDense index successfully created!")

    print("Embedding shape:", embeddings.shape)

    print("Saved:", embeddings_path)
    print("Saved:", metadata_path)


if __name__ == "__main__":
    main()
