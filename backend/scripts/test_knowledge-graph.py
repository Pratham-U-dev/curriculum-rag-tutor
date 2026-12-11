from app.knowledge_graph.graph_retrieval import GraphRetriever


def test_graph_retriever():
    graph = GraphRetriever()
    concept_id = "jemh104__quadratic_formula"
    ctx = graph.get_concept_context(concept_id)

    assert ctx is not None, f"Concept {concept_id} not found in graph"
    assert ctx["concept"]["id"] == concept_id

    print(f"Concept: {ctx['concept'].get('name')}")
    print(f"  Prerequisites: {len(ctx['prerequisites'])}")
    print(f"  Unlocks:       {len(ctx['unlocks'])}")
    print(f"  Misconceptions:{len(ctx['misconceptions'])}")
    print(f"  Formulas:      {len(ctx['formulas'])}")
    print(f"  Figures:       {len(ctx['figures'])}")

    expanded = graph.expand_from_chunks([{"concept_ids": [concept_id]}])
    assert len(expanded) == 1


if __name__ == "__main__":
    test_graph_retriever()
    print("Phase 3 verification passed.")
