import os
import re
from google import genai


SYSTEM_PROMPT = (
    "You are a Class 10 NCERT Mathematics tutor. "
    "Answer the student's question using ONLY the provided Textbook Evidence and "
    "Curriculum Knowledge Graph Context. "
    "Cite supporting evidence inline using the exact chunk IDs in square brackets, "
    "for example [jemh104::page_005::chunk_000]. "
    "If the provided evidence is insufficient to answer the question, clearly say so "
    "instead of guessing. Keep explanations clear, accurate, and pedagogical."
)


class RAGGenerator:
    """Generates grounded answers with citations using gemini-2.5-flash."""

    def __init__(self, api_key=None, model="gemini-2.5-flash"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key)
        self.model = model

    def generate(self, manifest):
        """Generate a grounded answer from a GroundedManifest."""
        if not manifest.has_sufficient_evidence:
            return {
                "answer": (
                    "I don't have enough curriculum evidence to answer this question "
                    f"reliably. ({manifest.insufficient_reason})"
                ),
                "citations": [],
                "grounded": False,
            }

        history_block = ""
        if manifest.history:
            turns = "\n".join(f"{t['role'].capitalize()}: {t['text']}" for t in manifest.history[-4:])
            history_block = f"### Recent Conversation\n{turns}\n\n"

        guidance_block = ""
        if manifest.pedagogical_guidance:
            guidance_block = f"### Pedagogical Guidance\n{manifest.pedagogical_guidance}\n\n"

        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"{guidance_block}"
            f"{history_block}"
            f"{manifest.context_text}\n\n"
            f"### Student Question\n{manifest.query}\n\n"
            f"### Grounded Answer\n"
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )
        answer_text = (response.text or "").strip()

        valid_ids = {c.get("chunk_id") for c in manifest.evidence_chunks}
        found_citations = [
            cid for cid in re.findall(r"\[([^\[\]]+)\]", answer_text)
            if cid in valid_ids
        ]
        # Preserve order while deduplicating
        citations = list(dict.fromkeys(found_citations))

        return {
            "answer": answer_text,
            "citations": citations,
            "grounded": True,
            "prompt": prompt,
        }
