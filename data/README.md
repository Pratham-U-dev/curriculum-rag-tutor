# Data Directory

> **TL;DR:** `data/rag_store/` holds the pre-built Grade 10 Mathematics RAG knowledge store: **1,017** text chunks (`chunks.jsonl`), **108** concept cards (`concepts.json`), a **3,562-node / 2,617-edge** knowledge graph (`graph.json`), formula links (`formula_links.json`), visual figure specs (`concept_figures.json` + `figure_specs/`), and store stats (`meta.json`).

This directory contains the pre-built RAG (Retrieval-Augmented Generation) knowledge store used by the Curriculum RAG system, stored under `rag_store/`.

## Folder Structure

```text
data/
├── README.md
└── rag_store/
    ├── chunks.jsonl          # Text & caption chunks for retrieval (1,017 chunks)
    ├── concepts.json         # Concept cards with prerequisites, misconceptions & probes (108 concepts)
    ├── graph.json            # Directed knowledge graph (3,562 nodes, 2,617 edges)
    ├── formula_links.json    # Links between formulas and concepts
    ├── concept_figures.json  # Index mapping concept IDs to figure scene specs
    ├── meta.json             # Store-level metadata, counts, and enrichment stats
    └── figure_specs/         # Visual scene specs (.scene.json / .json) and preview GIFs (.preview.gif)
```

## Main Files in `rag_store/`

### `chunks.jsonl`
Newline-delimited JSON (`.jsonl`) containing **1,017** retrievable chunks extracted from 17 source documents (16 Grade 10 Mathematics chapters). Each line is a JSON object with fields such as:
- `chunk_id`, `doc_id`, `source_path`, `page`
- `text`: Chunk content
- `kind`: e.g. `page_text`
- `concept_ids` & `concept_scores`: Linked concepts and relevance scores
- `pedagogical_role`: e.g. `explanation`, `worked_example`, `bridge_recall`, `practice`, `definition`, `summary`, `application`, `challenge`, `historical_note`
- `difficulty`, `representations`, `bloom_level`

### `concepts.json`
A JSON array of **108** structured concept cards. Each concept includes:
- `concept_id`, `chapter_doc`, `name`, `aliases`, `summary`
- `prerequisites`, `representations`, `difficulty`
- `misconceptions`: Common student misconceptions
- `integration_links`: Cross-concept/representation links
- `ct_probes`: Critical-thinking probes (`kind`, `question`, `expected_insight`)

### `graph.json`
A directed knowledge graph (`directed: true`, `multigraph: false`) with **3,562 nodes** and **2,617 edges** connecting chapters, concepts, formulas, examples, exercises, misconceptions, problem schemas, CT probes, figures, tables, and Grade 9 bridge concepts.

### `formula_links.json`
Metadata and mappings linking extracted formulas to their corresponding concepts, including scoring parameters (`weight_page`, `weight_name`, `bonus_definitional`, `penalty_instance`, `threshold`, `top_k_concepts`) and per-chapter coverage stats.

### `concept_figures.json` & `figure_specs/`
- `concept_figures.json`: Maps `concept_id`s to their visual figure specifications (scene file path, `beats`, `title`, `shape`).
- `figure_specs/`: Contains `.scene.json` (and `.json`) scene specifications along with `.preview.gif` visual previews for concepts (e.g., `jemh104__quadratic_formula.*`, `jemh107__distance_formula.json`).

## Metadata (`meta.json`)

`meta.json` records store-level configuration, dataset statistics, and enrichment summaries:
- **Schema & Models**: `store_schema_version` (`2`), `embedding_model` (`gemini-embedding-001`), `generation_model` (`gemini-2.5-flash`)
- **Corpus & Graph Counts**: `num_docs` (`17`), `num_chunks` (`1017`), `seed` (`"16 chapters"`), `num_concepts` (`108`), `graph_nodes` (`3562`), `graph_edges` (`2617`)
- **Breakdowns**:
  - `node_type_counts`: Counts per node type (`chapter`, `concept`, `formula`, `example`, `exercise`, `misconception`, `problem_schema`, `ct_probe`, `figure`, `application`, `external_concept`, `bridge_chunk`, `table`, `grade9_concept`, `representation`)
  - `edge_type_counts`: Counts per edge type (`transfers_to`, `probes`, `represented_by`, `has_formula`, `has_schema`, `has_misconception`, `prerequisite_of`, `evidence_for`, `bridges_to`, `contains`, `has_exercise`, `has_example`, `illustrated_by`, `instantiated_by`, `integrates_with`)
  - `chunk_role_counts`: Distribution of chunks across `pedagogical_role` values
- **Enrichment Phases**:
  - `phase1_enrichment`: Enriched cards (`108`), misconceptions (`276`), problem schemas (`245`), hint chains (`908`), repaired edges (`184`)
  - `phase2_visual_assets`: Cropped nodes (`888`), semantic enriched (`244`), caption chunks (`244`)
  - `phase3_bridges`: Grade 9 concepts (`62`), bridge recap chunks (`64`)
