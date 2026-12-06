
import json
from pathlib import Path
from collections import Counter

# Locate the dataset
DATA_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "rag_store"
)


def load_json(filename):
    path = DATA_DIR / filename

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def inspect_chunks():
    chunks_path = DATA_DIR / "chunks.jsonl"

    chunks = []

    with open(chunks_path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    print("\n--- CHUNK INFORMATION ---")
    print("Total chunks:", len(chunks))

    print("\nAvailable fields:")
    print(list(chunks[0].keys()))

    print("\nDocument distribution:")
    print(Counter(c["doc_id"] for c in chunks))

    print("\nPedagogical roles:")
    print(Counter(c["pedagogical_role"] for c in chunks))

    print("\nSample chunk:")
    print(chunks[0]["text"][:500])

    return chunks


def inspect_concepts():
    concepts = load_json("concepts.json")

    print("\n--- CONCEPT INFORMATION ---")
    print("Total concepts:", len(concepts))

    for concept in concepts:
        if concept["chapter_doc"] == "jemh104":
            print(
                concept["name"],
                "->",
                concept["concept_id"]
            )


def inspect_graph():
    graph = load_json("graph.json")

    print("\n--- KNOWLEDGE GRAPH ---")
    print("Total nodes:", len(graph["nodes"]))
    print("Total edges:", len(graph["edges"]))

    print("\nSample relationships:")

    for edge in graph["edges"][:5]:
        print(
            edge["source"],
            "--",
            edge["relation"],
            "-->",
            edge["target"]
        )


if __name__ == "__main__":
    inspect_chunks()
    inspect_concepts()
    inspect_graph()
