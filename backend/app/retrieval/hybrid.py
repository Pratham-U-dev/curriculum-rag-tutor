
class HybridRetriever:

    def __init__(
        self,
        bm25_retriever,
        dense_retriever,
        rrf_k=60
    ):
        self.bm25_retriever = bm25_retriever
        self.dense_retriever = dense_retriever
        self.rrf_k = rrf_k

    def search(
        self,
        query,
        top_k=5,
        candidate_k=20
    ):

        # Step 1: Retrieve candidates from both systems
        bm25_results = self.bm25_retriever.search(
            query,
            top_k=candidate_k
        )

        dense_results = self.dense_retriever.search(
            query,
            top_k=candidate_k
        )

        # Step 2: Store combined results
        fused_results = {}

        # Step 3: Process BM25 rankings
        self._add_rankings(
            fused_results,
            bm25_results,
            source="bm25"
        )

        # Step 4: Process Dense rankings
        self._add_rankings(
            fused_results,
            dense_results,
            source="dense"
        )

        # Step 5: Sort by RRF score
        ranked_results = sorted(
            fused_results.values(),
            key=lambda item: item["rrf_score"],
            reverse=True
        )

        # Step 6: Return top results
        return ranked_results[:top_k]

    def _add_rankings(
        self,
        fused_results,
        results,
        source
    ):

        seen_in_source = set()

        for rank, result in enumerate(results, start=1):

            chunk_id = result["chunk_id"]

            if not chunk_id or chunk_id == "unknown":
                raise ValueError(
                    "Every retrieved chunk must have a valid chunk_id."
                )

            if chunk_id in seen_in_source:
                continue

            seen_in_source.add(chunk_id)

            # Create entry if this chunk is new
            if chunk_id not in fused_results:

                fused_results[chunk_id] = {
                    **result,
                    "rrf_score": 0.0,
                    "retrieval_sources": [],
                    "bm25_rank": None,
                    "dense_rank": None
                }

            # Calculate Reciprocal Rank Fusion contribution
            contribution = 1 / (self.rrf_k + rank)

            fused_results[chunk_id]["rrf_score"] += contribution

            fused_results[chunk_id]["retrieval_sources"].append(
                source
            )

            fused_results[chunk_id][f"{source}_rank"] = rank
