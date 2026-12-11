from dataclasses import dataclass, field


def detect_intent(query: str) -> str:
    """Detect pedagogical intent from a student's query."""
    q = query.lower()
    if any(w in q for w in ("example", "sample", "solve", "practice", "problem")):
        return "example"
    if any(w in q for w in ("doubt", "confused", "don't understand", "didn't understand", "simpler", "easier", "why")):
        return "doubt"
    if any(w in q for w in ("deeper", "advanced", "next", "more", "harder", "prove")):
        return "deeper"
    return "explain"


@dataclass
class LearnerState:
    """Tracks a student's ZPD level, concept mastery, and recent chat history."""

    session_id: str = "default"
    mastery: dict = field(default_factory=dict)
    history: list = field(default_factory=list)

    def get_mastery(self, concept_id: str) -> float:
        return self.mastery.get(concept_id, 0.5)

    def get_zpd_range(self, concept_ids: list) -> tuple:
        """Return (min_difficulty, max_difficulty) on a 1-10 scale."""
        if not concept_ids:
            return (2, 6)
        avg_mastery = sum(self.get_mastery(c) for c in concept_ids) / len(concept_ids)
        center = max(2, min(9, round(avg_mastery * 10)))
        return (max(1, center - 2), min(10, center + 2))

    def update(self, concept_ids: list, intent: str):
        """Adjust concept mastery based on the student's follow-up intent."""
        delta = 0.0
        if intent == "doubt":
            delta = -0.15
        elif intent == "deeper":
            delta = 0.15
        elif intent == "explain":
            delta = 0.05

        for cid in concept_ids:
            current = self.get_mastery(cid)
            self.mastery[cid] = max(0.1, min(1.0, round(current + delta, 2)))

    def add_turn(self, role: str, text: str):
        self.history.append({"role": role, "text": text})
        if len(self.history) > 10:
            self.history = self.history[-10:]
