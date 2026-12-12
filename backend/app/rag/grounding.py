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


def _format_misconception(m):
    parts = [f"- Misconception: {m['text']}"]
    if m.get("why_wrong"):
        parts.append(f"  Why wrong: {m['why_wrong']}")
    if m.get("correct_idea"):
        parts.append(f"  Correct idea: {m['correct_idea']}")
    hint_chain = m.get("hint_chain", [])
    if hint_chain:
        hints = " | ".join(
            f"L{h['level']} ({h['kind']}): {h['text']}" for h in hint_chain
        )
        parts.append(f"  Hint chain: {hints}")
    return "\n".join(parts)


def _format_concept_context(ctx, intent="explain"):
    concept = ctx["concept"]
    card = ctx.get("concept_card") or {}

    lines = [f"Concept: {concept['name']} ({concept['id']})"]
    if card.get("difficulty") is not None:
        lines.append(f"  Difficulty: {card['difficulty']}/10")
    if card.get("vocabulary"):
        lines.append(f"  Key Vocabulary: {', '.join(card['vocabulary'])}")

    prereqs = [p["name"] for p in ctx.get("prerequisites", [])]
    if prereqs:
        lines.append(f"  Prerequisites: {', '.join(prereqs)}")

    formulas = [f["formula"] for f in ctx.get("formulas", [])]
    if formulas:
        lines.append(f"  Formulas: {'; '.join(formulas)}")

    misconceptions = ctx.get("misconceptions", [])
    if misconceptions:
        lines.append("  Misconceptions & 3-Level Hints:")
        for m in misconceptions:
            lines.append(_format_misconception(m))

    if intent == "example" and card.get("applications"):
        apps = [f"{a['text']} ({a['domain']})" for a in card["applications"]]
        lines.append(f"  Applications: {'; '.join(apps)}")

    if intent == "deeper" and card.get("ct_probes"):
        probes = [f"[{p['kind']}] {p['question']}" for p in card["ct_probes"]]
        lines.append(f"  CT Probes: {'; '.join(probes)}")

    if card.get("metacognitive_prompts"):
        target_when = "after_struggle" if intent == "doubt" else "after_success"
        prompts = [
            mp["prompt"] for mp in card["metacognitive_prompts"] if mp.get("when") == target_when
        ]
        if prompts:
            lines.append(f"  Metacognitive Prompt ({target_when}): {prompts[0]}")

    return "\n".join(lines)


def build_grounded_manifest(
    query,
    chunks,
    concept_contexts=None,
    min_chunks=1,
    min_rrf_score=0.0,
    pedagogical_guidance="",
    history=None,
    intent="explain",
):
    """Assemble a GroundedManifest from retrieved chunks, graph context, and concept cards."""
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
        cid = chunk["chunk_id"]
        role = chunk.get("pedagogical_role", "explanation")
        page = chunk.get("page", "?")
        text = chunk["text"].strip()
        sections.append(f"[{cid}] (page {page}, role: {role})\n{text}")

    if concept_contexts:
        sections.append("\n### Curriculum Knowledge Graph & Concept Cards")
        for ctx in concept_contexts:
            sections.append(_format_concept_context(ctx, intent=intent))

    return GroundedManifest(
        query=query,
        has_sufficient_evidence=True,
        evidence_chunks=chunks,
        concept_contexts=concept_contexts,
        context_text="\n\n".join(sections),
        pedagogical_guidance=pedagogical_guidance,
        history=history or [],
    )
