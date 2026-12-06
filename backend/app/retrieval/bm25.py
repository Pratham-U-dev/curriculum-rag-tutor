
import re
from rank_bm25 import BM25Okapi


class BM25Retriever:

    def __init__(self, chunks):
       

        self.chunks = chunks

        # Extract text from each chunk
        self.documents = [
            chunk.get("text", "")
            for chunk in chunks
        ]

        # Tokenize all documents
        self.tokenized_documents = [
            self.tokenize(document)
            for document in self.documents
        ]

        # Build BM25 index
        self.bm25 = BM25Okapi(
            self.tokenized_documents
        )

        print(
            f"BM25 index created for "
            f"{len(self.documents)} chunks."
        )

    @staticmethod
    def tokenize(text):
       
        return re.findall(
            r"\w+",
            text.lower()
        )

    def search(self, query, top_k=5):
       

        query_tokens = self.tokenize(query)

        if not query_tokens:
            return []

        # Calculate BM25 scores
        scores = self.bm25.get_scores(query_tokens)

        # Sort documents by score
        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        results = []

        for index in ranked_indices[:top_k]:

            chunk = self.chunks[index]

            results.append({
                "chunk_id": chunk.get(
                    "chunk_id",
                    chunk.get("id", "unknown")
                ),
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
