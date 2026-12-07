
import json
import numpy as np

from pathlib import Path


class DenseRetriever:

    def __init__(
        self,
        chunks,
        embedder,
        index_dir
    ):

        self.embedder = embedder

        index_dir = Path(index_dir)

        embeddings_path = index_dir / "embeddings.npy"
        metadata_path = index_dir / "metadata.json"

        # Load stored vectors
        self.embeddings = np.load(embeddings_path)

        # Load vector metadata
        with open(metadata_path, "r", encoding="utf-8") as file:
            metadata = json.load(file)

        self.chunk_ids = metadata["chunk_ids"]

        # Map chunk IDs to original chunk data
        self.chunks_by_id = {
            chunk["chunk_id"]: chunk
            for chunk in chunks
        }

        # Validate index
        if len(self.embeddings) != len(self.chunk_ids):
            raise ValueError(
                "Embedding and metadata counts do not match."
            )

        if self.embeddings.shape[1] != self.embedder.dimensions:
            raise ValueError(
                "Embedding dimensions do not match query model."
            )

        # Precalculate document vector norms
        self.norms = np.linalg.norm(
            self.embeddings,
            axis=1
        )

        print(
            f"Dense index loaded: "
            f"{len(self.chunk_ids)} vectors."
        )

    def search(self, query, top_k=5):

        # Generate query embedding
        query_vector = self.embedder.embed_query(query)

        query_norm = np.linalg.norm(query_vector)

        if query_norm == 0:
            return []

        # Calculate cosine similarity
        denominator = self.norms * query_norm

        scores = np.divide(
            self.embeddings @ query_vector,
            denominator,
            out=np.zeros(len(self.norms)),
            where=denominator != 0
        )

        # Rank results
        ranked_indices = np.argsort(scores)[::-1][:top_k]

        results = []

        for index in ranked_indices:

            chunk_id = self.chunk_ids[index]

            chunk = self.chunks_by_id.get(chunk_id)

            if chunk is None:
                continue

            results.append({
                "chunk_id": chunk_id,
                "doc_id": chunk.get("doc_id", "unknown"),
                "page": chunk.get("page", "unknown"),
                "text": chunk.get("text", ""),
                "score": float(scores[index]),
                "pedagogical_role": chunk.get(
                    "pedagogical_role",
                    "unknown"
                )
            })

        return results
