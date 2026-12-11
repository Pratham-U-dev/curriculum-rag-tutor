from dataclasses import dataclass, field


@dataclass
class GroundedManifest:
    """Structured evidence bundle passed to the LLM for grounded generation."""

    query: str
    has_sufficient_evidence: bool
    evidence_chunks: list = field(default_factory=list)
    concept_contexts: list = field(default_factory=list)
    context_text: str = ""
    insufficient_reason: str = ""
    pedagogical_guidance: str = ""
    history: list = field(default_factory=list)


def _format_concept_context(ctx):
    concept = ctx.get("concept", {})
    name = concept.get("name") or concept.get("id", "Unknown")
    prereqs = [p.get("name") or p.get("id") for p in ctx.get("prerequisites", [])]
    misconceptions = [
        m.get("description") or m.get("name") or m.get("id")
        for m in ctx.get("misconceptions", [])
    ]
    formulas = [f.get("latex") or f.get("name") or f.get("id") for f in ctx.get("formulas", [])]

    lines = [f"Concept: {name} ({concept.get('id', '')})"]
    if prereqs:
        lines.append(f"  Prerequisites: {', '.join(prereqs)}")
    if misconceptions:
        lines.append(f"  Common Misconceptions: {'; '.join(misconceptions)}")
    if formulas:
        lines.append(f"  Formulas: {'; '.join(formulas)}")
    return "\n".join(lines)


def build_grounded_manifest(
    query,
    chunks,
    concept_contexts=None,
    min_chunks=1,
    min_rrf_score=0.0,
    pedagogical_guidance="",
    history=None,
):
    """Assemble a GroundedManifest from retrieved chunks and graph context."""
    concept_contexts = concept_contexts or []

    if not chunks or len(chunks) < min_chunks:
        return GroundedManifest(
            query=query,
            has_sufficient_evidence=False,
            insufficient_reason="No relevant curriculum chunks were retrieved for this query.",
        )

    top_score = float(chunks[0].get("rrf_score", chunks[0].get("score", 0.0)))
    if top_score < min_rrf_score:
        return GroundedManifest(
            query=query,
            has_sufficient_evidence=False,
            insufficient_reason="Retrieved chunks did not meet the minimum relevance threshold.",
        )

    sections = ["### Textbook Evidence"]
    for chunk in chunks:
        cid = chunk.get("chunk_id", "unknown")
        role = chunk.get("pedagogical_role", "explanation")
        page = chunk.get("page", "?")
        text = chunk.get("text", "").strip()
        sections.append(f"[{cid}] (page {page}, role: {role})\n{text}")

    if concept_contexts:
        sections.append("\n### Curriculum Knowledge Graph Context")
        for ctx in concept_contexts:
            sections.append(_format_concept_context(ctx))

    return GroundedManifest(
        query=query,
        has_sufficient_evidence=True,
        evidence_chunks=chunks,
        concept_contexts=concept_contexts,
        context_text="\n\n".join(sections),
        pedagogical_guidance=pedagogical_guidance,
        history=history or [],
    )
