import time

from app.query import CurriculumRAGPipeline


EVAL_SET = [
    {
        "query": "What is the Fundamental Theorem of Arithmetic?",
        "expected_concepts": {"jemh101__fundamental_theorem_of_arithmetic"},
    },
    {
        "query": "What is the quadratic formula for finding roots?",
        "expected_concepts": {"jemh104__quadratic_formula", "jemh104__roots_of_quadratic_equation"},
    },
    {
        "query": "How do you find the distance between two points in coordinate geometry?",
        "expected_concepts": {"jemh107__distance_formula"},
    },
]


def precision_at_k(relevant_flags, k):
    top = relevant_flags[:k]
    return sum(top) / k if k > 0 else 0.0


def recall_at_k(relevant_flags, total_relevant, k):
    if total_relevant == 0:
        return 0.0
    return sum(relevant_flags[:k]) / total_relevant


def mrr(relevant_flags):
    for idx, is_rel in enumerate(relevant_flags, start=1):
        if is_rel:
            return 1.0 / idx
    return 0.0


def groundedness_score(citations, retrieved_ids):
    if not citations:
        return 0.0
    valid = sum(1 for c in citations if c in retrieved_ids)
    return valid / len(citations)


def run_with_retry(fn, max_retries=3, base_delay=2.0):
    for attempt in range(1, max_retries + 1):
        try:
            return fn()
        except Exception as exc:
            if attempt == max_retries:
                print(f"  [ERROR] Failed after {max_retries} attempts: {exc}")
                return None
            wait = base_delay * attempt
            print(f"  [RETRY {attempt}/{max_retries}] {exc} — waiting {wait}s...")
            time.sleep(wait)


def evaluate(k=5):
    pipeline = CurriculumRAGPipeline()
    chunks_by_id = {c["chunk_id"]: c for c in pipeline.chunks}
    p_scores, r_scores, mrr_scores, g_scores = [], [], [], []

    for item in EVAL_SET:
        q = item["query"]
        expected = item["expected_concepts"]
        print(f"\nQuery: {q}")

        t0 = time.time()
        result = run_with_retry(lambda: pipeline.query(q, top_k=k))
        if result is None:
            continue

        elapsed = round(time.time() - t0, 2)
        chunks = result.get("chunks", [])
        retrieved_ids = [c["chunk_id"] for c in chunks]
        rel_flags = [
            bool(set(chunks_by_id.get(cid, {}).get("concept_ids", [])) & expected)
            for cid in retrieved_ids
        ]
        total_rel = max(1, sum(rel_flags))

        p = precision_at_k(rel_flags, k)
        r = recall_at_k(rel_flags, total_rel, k)
        m = mrr(rel_flags)
        g = groundedness_score(result.get("citations", []), set(retrieved_ids))

        p_scores.append(p)
        r_scores.append(r)
        mrr_scores.append(m)
        g_scores.append(g)

        print(f"  Retrieved: {retrieved_ids}")
        print(f"  Relevant?: {rel_flags}")
        print(f"  Time: {elapsed}s | P@{k}: {p:.2f} | R@{k}: {r:.2f} | MRR: {m:.2f} | Groundedness: {g:.2f}")

    if p_scores:
        n = len(p_scores)
        print("\n=== Average Metrics ===")
        print(f"Precision@{k}:  {sum(p_scores) / n:.3f}")
        print(f"Recall@{k}:     {sum(r_scores) / n:.3f}")
        print(f"MRR:            {sum(mrr_scores) / n:.3f}")
        print(f"Groundedness:   {sum(g_scores) / n:.3f}")


if __name__ == "__main__":
    evaluate(k=5)
