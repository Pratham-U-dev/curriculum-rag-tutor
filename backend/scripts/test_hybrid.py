
from app.retrieval.hybrid import HybridRetriever


class MockRetriever:

    def __init__(self, results):
        self.results = results

    def search(self, query, top_k=5):
        return self.results[:top_k]


bm25_results = [
    {"chunk_id": "A", "text": "Chunk A", "score": 8.5},
    {"chunk_id": "B", "text": "Chunk B", "score": 7.2},
    {"chunk_id": "C", "text": "Chunk C", "score": 5.1},
]

dense_results = [
    {"chunk_id": "B", "text": "Chunk B", "score": 0.92},
    {"chunk_id": "D", "text": "Chunk D", "score": 0.88},
    {"chunk_id": "A", "text": "Chunk A", "score": 0.85},
]

bm25 = MockRetriever(bm25_results)
dense = MockRetriever(dense_results)

hybrid = HybridRetriever(bm25, dense)

results = hybrid.search(
    "test query",
    top_k=4,
    candidate_k=3
)

for result in results:
    print(
        result["chunk_id"],
        round(result["rrf_score"], 6),
        result["retrieval_sources"]
    )
