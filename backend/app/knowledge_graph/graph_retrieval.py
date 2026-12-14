import json
from pathlib import Path
import networkx as nx


DEFAULT_GRAPH_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "rag_store"
    / "graph.json"
)

PEDAGOGICAL_RELATIONS = (
    "prerequisite_of",
    "has_misconception",
    "has_formula",
    "illustrated_by",
)


class GraphRetriever:
    """Traverses the curriculum knowledge graph using NetworkX."""

    def __init__(self, graph_path=None):
        self.graph_path = Path(graph_path) if graph_path else DEFAULT_GRAPH_PATH
        with open(self.graph_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        edges_key = "edges" if "edges" in data else "links"
        self.graph = nx.node_link_graph(data, edges=edges_key)

    def get_node(self, node_id):
        """Return the node dict for node_id, or None if not found."""
        if node_id not in self.graph:
            return None
        return {"id": node_id, **self.graph.nodes[node_id]}

    def get_neighbors(self, node_id, relations=None, direction="outgoing"):
        """Return neighbor nodes connected by the given relation(s)."""
        if node_id not in self.graph:
            return []

        allowed = set(relations) if relations else None
        results = []

        if direction in ("outgoing", "both"):
            for _, target, attrs in self.graph.out_edges(node_id, data=True):
                rel = attrs.get("relation")
                if allowed and rel not in allowed:
                    continue
                results.append({
                    "id": target,
                    **self.graph.nodes[target],
                    "relation": rel,
                    "direction": "outgoing",
                })

        if direction in ("incoming", "both"):
            for source, _, attrs in self.graph.in_edges(node_id, data=True):
                rel = attrs.get("relation")
                if allowed and rel not in allowed:
                    continue
                results.append({
                    "id": source,
                    **self.graph.nodes[source],
                    "relation": rel,
                    "direction": "incoming",
                })

        return results

    def get_concept_context(self, concept_id):
        """Gather prerequisites, unlocks, misconceptions, formulas, and figures."""
        concept = self.get_node(concept_id)
        if not concept:
            return None

        return {
            "concept": concept,
            "prerequisites": self.get_neighbors(
                concept_id, relations=["prerequisite_of"], direction="incoming"
            ),
            "unlocks": self.get_neighbors(
                concept_id, relations=["prerequisite_of"], direction="outgoing"
            ),
            "misconceptions": self.get_neighbors(
                concept_id, relations=["has_misconception"], direction="outgoing"
            ),
            "formulas": self.get_neighbors(
                concept_id, relations=["has_formula"], direction="outgoing"
            ),
            "figures": self.get_neighbors(
                concept_id, relations=["illustrated_by"], direction="outgoing"
            ),
        }

    def expand_from_chunks(self, chunks, max_concepts=5):
        """Extract unique concept_ids from retrieved chunks and return graph contexts."""
        seen = set()
        contexts = []

        for chunk in chunks:
            for concept_id in chunk.get("concept_ids", []):
                if concept_id in seen:
                    continue
                seen.add(concept_id)
                ctx = self.get_concept_context(concept_id)
                if ctx:
                    contexts.append(ctx)
                if len(contexts) >= max_concepts:
                    return contexts

        return contexts


# --- Previous manual adjacency-list implementation (kept for reference) ---
# from collections import defaultdict
#
# class ManualGraphRetriever:
#     def __init__(self, graph_path=None):
#         self.graph_path = Path(graph_path) if graph_path else DEFAULT_GRAPH_PATH
#         self.nodes_by_id = {}
#         self.out_edges = defaultdict(list)
#         self.in_edges = defaultdict(list)
#         self._load_graph()
#
#     def _load_graph(self):
#         with open(self.graph_path, "r", encoding="utf-8") as file:
#             data = json.load(file)
#         for node in data.get("nodes", []):
#             node_id = node.get("id")
#             if node_id:
#                 self.nodes_by_id[node_id] = node
#         edges = data.get("edges") or data.get("links") or []
#         for edge in edges:
#             source = edge.get("source")
#             target = edge.get("target")
#             if source and target:
#                 self.out_edges[source].append(edge)
#                 self.in_edges[target].append(edge)
#
#     def get_node(self, node_id):
#         return self.nodes_by_id.get(node_id)
#
#     def get_neighbors(self, node_id, relations=None, direction="outgoing"):
#         allowed = set(relations) if relations else None
#         results = []
#         if direction in ("outgoing", "both"):
#             for edge in self.out_edges.get(node_id, []):
#                 rel = edge.get("relation")
#                 if allowed and rel not in allowed:
#                     continue
#                 target_node = self.nodes_by_id.get(edge["target"])
#                 if target_node:
#                     results.append({**target_node, "relation": rel, "direction": "outgoing"})
#         if direction in ("incoming", "both"):
#             for edge in self.in_edges.get(node_id, []):
#                 rel = edge.get("relation")
#                 if allowed and rel not in allowed:
#                     continue
#                 source_node = self.nodes_by_id.get(edge["source"])
#                 if source_node:
#                     results.append({**source_node, "relation": rel, "direction": "incoming"})
#         return results
