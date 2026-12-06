# Research & Domain Analysis: Curriculum Knowledge Graph (CKG) & Retrieval Architecture

**Date:** 2026-11-03  
**Target Codebase:** `cloud_tutor`  
**Primary Sources:**
- `server/rag_store/meta.json` (Knowledge graph topology, schema version, and node/edge statistics)
- `server/rag_store/graph.json` (3,562 NetworkX nodes and 2,617 edges)
- `server/rag_store/concepts.json` (108 NCERT Class 10 concept cards with pedagogical attributes)
- `server/rag_store/chunks.jsonl` (1,017 instructional chunks with pedagogical roles and difficulties)
- `server/query.py` & `server/retrieval/interface.py` (8-term reranking, bridge gate, cohesion filter, evidence assembly)
- `server/rag_core.py` (Embedding cache, BM25 + dense ranking, concept resolution)
- `server/learner_state.py` (ZPD band mappings, mastery calculations, hope rolling scores)
- `docs/architecture/RUNTIME_SYSTEM_DATAFLOW_AND_INTER_LAYER_CONTRACTS.md` (10-phase runtime pipeline)
- `CONTEXT.md` (Domain glossary & canonical language)

---

## 1. Executive Summary & Graph Overview

The **Curriculum Knowledge Graph (CKG)** is the ontological and pedagogical backbone of the Wini AI Tutor. Rather than functioning as a flat document index or a naive vector store, the CKG models the entire Class 10 NCERT Mathematics syllabus as a multi-relational, pedagogically-annotated graph.

Every concept in the curriculum is interconnected with its epistemological representations, common student misconceptions, cognitive probes, problem schemas, procedural formulas, prerequisite foundations from Class 9, and cross-concept transfer links.

```mermaid
flowchart TD
    subgraph ChapterNode["Curriculum Unit"]
        CH["Chapter Node (16 Chapters)"]
    end

    subgraph ConceptCore["Active Concept (108 Concepts)"]
        C["Concept Card<br/>(id, name, difficulty, vocabulary)"]
    end

    subgraph CognitiveAndMisconceptions["Diagnostics & Scaffolding"]
        MISC["Misconceptions (276)<br/>(diagnostic_question, why_wrong)"]
        PROBE["CT Probes (324)<br/>(bloom_level, expected_insight)"]
        SCHEMA["Problem Schemas (245)<br/>(method_steps, trap_steps)"]
        EX["Examples (286) & Exercises (647)<br/>(difficulty 1-10, hint_chain)"]
    end

    subgraph FoundationsAndTransfers["Cross-Curriculum Graph"]
        G9["Grade 9 Bridges (62)<br/>(bridge_recap, diagnostic)"]
        REP["Representations (8)<br/>(algebraic, geometric, verbal...)"]
        FORM["Formulas (911) & Figures (181)"]
    end

    CH -->|contains| C
    C -->|represented_by| REP
    C -->|has_misconception| MISC
    C -->|has_schema| SCHEMA
    C -->|probes| PROBE
    C -->|has_example| EX
    C -->|has_formula| FORM
    C -->|illustrated_by| FORM
    C -->|transfers_to| C
    C -->|integrates_with| C
    G9 -->|bridges_to| C
```

---

## 2. Graph Census: Nodes, Edges, and Topology

Per `server/rag_store/meta.json` and `server/rag_store/graph.json`:
- **Total Graph Nodes:** **3,562**
- **Total Graph Edges:** **2,617**
- **Textual Evidence Chunks:** **1,017** in `chunks.jsonl`
- **Syllabus Chapters:** **16** (14 NCERT chapters + 2 Appendices)
- **Core Curriculum Concepts:** **108**

### 2.1 Complete Node Type Distribution (15 Semantic Types)

| Node Type | Count | Description / Role in Tutoring |
| :--- | :--- | :--- |
| `formula` | **911** | Algebraic, trigonometric, geometric identities and equations. |
| `exercise` | **647** | Formative problems with multi-level faded hint chains. |
| `ct_probe` | **324** | Critical thinking diagnostic questions probing deep comprehension. |
| `example` | **286** | Worked numerical examples with step-by-step derivations. |
| `misconception` | **276** | Cataloged cognitive misconceptions with diagnostic questions and corrective insights. |
| `problem_schema` | **245** | Structural problem templates detailing invariant method steps and common trap steps. |
| `application` | **227** | Real-world word problems and modelling scenarios. |
| `figure` | **181** | Diagrammatic assets, coordinate graphs, geometric figures, and scene specifications. |
| `external_concept` | **118** | Out-of-syllabus or advanced mathematical concepts referenced across links. |
| `concept` | **108** | The core canonical Class 10 NCERT concepts (Active Concept entities). |
| `bridge_chunk` | **89** | Specialized text chunks covering Class 9 prerequisite knowledge. |
| `table` | **64** | Data distribution tables, coefficient ratio matrices, and trig value tables. |
| `grade9_concept` | **62** | Foundational Grade 9 prerequisite concept anchors. |
| `chapter` | **16** | High-level textbook chapter containers (`jemh101` to `jemh1a2`). |
| `representation` | **8** | Cognitive modalities: algebraic, geometric/visual, verbal, numerical, tabular, diagrammatic, physical/kinesthetic, graphical. |

### 2.2 Complete Edge Type Distribution (15 Relational Predicates)

| Edge Relation | Count | Source Node $\rightarrow$ Target Node | Semantic Role |
| :--- | :--- | :--- | :--- |
| `transfers_to` | **433** | `concept` $\rightarrow$ `concept` | Near and far transfer pathways between mathematical ideas. |
| `probes` | **324** | `concept` $\rightarrow$ `ct_probe` | Direct mapping of critical thinking diagnostic probes to concepts. |
| `represented_by` | **310** | `concept` $\rightarrow$ `representation` | Connects concepts to valid cognitive representations. |
| `has_formula` | **266** | `concept` $\rightarrow$ `formula` | Mathematical equations associated with the concept. |
| `has_schema` | **245** | `concept` $\rightarrow$ `problem_schema` | Schema abstractions belonging to a concept. |
| `has_misconception` | **237** | `concept` $\rightarrow$ `misconception` | Cataloged cognitive traps stemming from this concept. |
| `prerequisite_of` | **129** | `concept` $\rightarrow$ `concept` | Internal intra-Class 10 dependency ordering. |
| `evidence_for` | **120** | `chunk` $\rightarrow$ `concept` | Grounded source text backing the concept card. |
| `bridges_to` | **110** | `grade9_concept` $\rightarrow$ `concept` | Prerequisite foundation linking Class 9 to Class 10. |
| `contains` | **108** | `chapter` $\rightarrow$ `concept` | Structural syllabus hierarchy. |
| `has_exercise` | **107** | `concept` $\rightarrow$ `exercise` | Practice problems bound to the concept. |
| `has_example` | **102** | `concept` $\rightarrow$ `example` | Fully solved NCERT textbook examples. |
| `illustrated_by` | **46** | `concept` $\rightarrow$ `figure` | Visual figures and coordinate plots demonstrating the concept. |
| `instantiated_by` | **43** | `problem_schema` $\rightarrow$ `example` | Concrete example problem instantiating a schema. |
| `integrates_with` | **37** | `concept` $\rightarrow$ `concept` | Knowledge Integration (KI) dual-representation links. |

---

## 3. How the Curriculum is Divided

The curriculum is structured hierarchically across **16 Chapters** containing **108 Concepts**.

### 3.1 Chapter Breakdown Matrix

| Doc ID | Chapter Name | Concepts | Example Concept Anchor | Difficulty Range |
| :--- | :--- | :--- | :--- | :--- |
| `jemh101` | **Real Numbers** | 8 | *Fundamental Theorem of Arithmetic* | 4 – 7 |
| `jemh102` | **Polynomials** | 7 | *Geometrical Meaning of Quadratic Zeroes* | 2 – 7 |
| `jemh103` | **Pair of Linear Equations in Two Variables** | 6 | *Coefficient Ratios Analysis* | 5 – 6 |
| `jemh104` | **Quadratic Equations** | 8 | *Discriminant and Nature of Roots* | 4 – 6 |
| `jemh105` | **Arithmetic Progressions** | 6 | *Sum of N Terms of an AP* | 3 – 6 |
| `jemh106` | **Similarity of Triangles** | 8 | *Basic Proportionality Theorem (BPT)* | 4 – 7 |
| `jemh107` | **Coordinate Geometry** | 8 | *Section Formula & Trisection* | 3 – 6 |
| `jemh108` | **Introduction to Trigonometry** | 8 | *Pythagorean Trigonometric Identities* | 5 – 7 |
| `jemh109` | **Some Applications of Trigonometry** | 5 | *Angle of Elevation and Depression* | 2 – 7 |
| `jemh110` | **Circles** | 5 | *Lengths of Tangents from External Point* | 3 – 6 |
| `jemh111` | **Areas Related to Circles** | 7 | *Area of Sector and Segment of a Circle* | 4 – 7 |
| `jemh112` | **Surface Areas and Volumes** | 5 | *Decomposition of Composite Solids* | 5 – 7 |
| `jemh113` | **Statistics** | 6 | *Median and Mode of Grouped Data* | 5 – 7 |
| `jemh114` | **Probability** | 7 | *Theoretical Probability & Sample Spaces* | 4 – 7 |
| `jemh1a1` | **Appendix 1: Proofs in Mathematics** | 7 | *Proof by Contradiction Method* | 4 – 7 |
| `jemh1a2` | **Appendix 2: Mathematical Modelling** | 7 | *Stages of Mathematical Modelling* | 4 – 6 |
| **Total** | **16 Chapters** | **108** | | **1 – 10 (Centered 2–8)** |

### 3.2 Anatomy of a Concept Card (`server/rag_store/concepts.json`)
Every one of the 108 concepts contains rich metadata:
- `concept_id`: Canonical unique identifier (e.g., `jemh104__quadratic_formula`).
- `chapter_doc`: Parent NCERT chapter identifier (e.g., `jemh104`).
- `name`: Human-readable mathematical name.
- `aliases`: Alternate terms and student colloquialisms.
- `summary`: Authoritative NCERT syllabus definition.
- `difficulty`: Calibrated baseline integer difficulty (scale 1–10).
- `vocabulary`: Key mathematical terminology.
- `representations`: Supported cognitive modes (`algebraic`, `geometric`, etc.).
- `misconceptions`: IDs of cataloged student misconceptions.
- `ct_probes`: IDs of critical thinking inquiry probes.
- `problem_schemas`: Procedural step breakdowns.
- `metacognitive_prompts`: Reflection questions triggered `after_struggle` or `after_success`.
- `transfer_links` & `integration_links`: Graph edges for far transfer and dual-representation linking.

---

## 4. Modeling of Example Difficulty & Scaffolding

Difficulty is explicitly quantified and dynamically governed by the **Zone of Proximal Development (ZPD)**.

### 4.1 Calibrated Difficulty Scale (1 to 10)
All 286 Examples, 647 Exercises, and 1,017 Chunks have assigned difficulty ratings:
- **Level 1–2 (Foundational / Recall):** Simple identification, single-step arithmetic, visual recognition (e.g., degree of linear polynomial, small prime factorization).
- **Level 3–4 (Procedural Routine):** Standard textbook algorithms (e.g., applying quadratic formula with integer roots, calculating $n$-th term of AP).
- **Level 5–6 (Intermediate Application):** Word problem formulation, multi-step substitution, middle-term splitting with radicals, geometric theorem applications.
- **Level 7–8 (Advanced Analysis / Synthesis):** Complex proofs (e.g. proving $\sqrt{p}$ is irrational, BPT converse), combinations of 3D solids, multi-stage trigonometric identities.
- **Level 9–10 (Challenge / Olympiad):** Non-routine synthesis, abstract mathematical modelling.

### 4.2 Dynamic ZPD Band Mapping (`server/learner_state.py`)
The system computes the learner's ZPD center and bandwidth dynamically from their measured mastery $m \in [0.0, 1.0]$:
$$\text{center} = 2.0 + 7.0 \times \max(0.0, \min(1.0, m))$$
$$\text{lo} = \max(1.0, \text{center} - 2.0), \quad \text{hi} = \min(10.0, \text{center} + 2.0)$$

- **Cold Start ($m = 0.20$):** Center = 3.4 (Band: 1.4 – 5.4)
- **Struggling / Beginner ($m = 0.0$):** Center = 2.0 (Band: 1.0 – 4.0)
- **Intermediate ($m = 0.50$):** Center = 5.5 (Band: 3.5 – 7.5)
- **Mastery ($m = 1.0$):** Center = 9.0 (Band: 7.0 – 10.0)

In retrieval reranking, candidate difficulty is evaluated against the ZPD center:
$$\text{difficulty\_fit} = \max\left(0.0, 1.0 - \frac{|\text{difficulty} - \text{center}|}{4.0}\right)$$

### 4.3 Faded Hint Chains for Exercises
Exercises do not provide binary answers. Instead, each exercise node contains a `hint_chain` with graduated assistance levels:
1. `level: 1` (`conceptual_nudge`): Reminds the learner of the relevant theorem or definition without revealing calculation steps.
2. `level: 2` (`structural_clue`): Sets up the equation structure or substitution framework.
3. `level: 3` (`faded_step`): Solves the first half of the algebraic manipulation, leaving the final deduction to the student.

---

## 5. What Happens After Reranking is Done?

Retrieval does not finish with the ranker output. An extensive deterministic safety, cohesion, and assembly pipeline executes before any evidence reaches the LLM.

```mermaid
sequenceDiagram
    participant Rerank as 8-Term Reranker
    participant Abstain as Floor & Abstention Gate
    participant Cohesion as Cohesion Filter
    participant Manifest as Grounded Manifest Builder
    participant Ledger as State & Learning Log
    participant Planner as Response Planner (Visual Gate)
    participant LLM as Response Generator (Gemini 2.5 Flash)

    Rerank->>Abstain: Top-K scored items
    Note over Abstain: Raw similarity >= 0.28 floor?<br/>If false, trigger abstention recovery
    Abstain->>Cohesion: Eligible evidence candidates
    Note over Cohesion: 1. 2-hop Ego graph radius<br/>2. Difficulty spread <= 3<br/>3. Misconception-probe pairing<br/>4. LLM Contradiction Check (>=3 types)
    Cohesion->>Manifest: Cohesive evidence items
    Note over Manifest: Assemble GroundedManifest<br/>grounding: manifest_only | method_only
    Manifest->>Ledger: Record served_items & Append learning_log.jsonl
    Manifest->>Planner: Deliver manifest to Phase 8
    Note over Planner: Evaluate VisualBenefitGate<br/>Generate Beat DAG & tools
    Planner->>LLM: Grounded prompt (Context + Manifest)
    LLM-->>LLM: Synthesize explanation strictly from evidence
```

### 5.1 Step 1: Absolute Floor & Abstention (`MIN_ABS_RELEVANCE = 0.28`)
Because relative normalization ($s / s_{\max}$) makes the top item score 1.0 even in an irrelevant pool, candidate raw similarity is checked against `0.28`. If no candidate clears this floor, the system **abstains** rather than returning the least-bad hallucinated match.

### 5.2 Step 2: Bundle Cohesion Filtering (`cohesion_filter`)
The evidence bundle undergoes strict structural verification:
1. **2-Hop Ego Scope:** Every item must lie within a 2-hop graph radius (`COHESION_HOPS = 2`) of the active concepts in the CKG. Unrelated mathematical artifacts are purged.
2. **Maximum Difficulty Spread ($\le 3$):** Across instructional chunks, $\max(\text{difficulty}) - \min(\text{difficulty}) \le 3$. Outliers furthest from the learner's ZPD center are dropped.
3. **Misconception Integrity:** A `correct_idea` or corrective figure is never admitted into the bundle unless its corresponding `misconception` node is present.
4. **LLM Contradiction Arbiter (Cost-Gated):** When the bundle combines $\ge 3$ distinct evidence sources (e.g. chunk + schema + figure), a lightweight Gemini call verifies that the materials do not contradict each other mathematically or notationally.

### 5.3 Step 3: Evidence Provenance Manifest Construction (`GroundedManifest`)
The verified evidence is locked into a canonical dataclass:
- `evidence`: Tuple of `GroundedEvidence` (with explicit `id`, `type`, `why`, and content).
- `bridge_ids` & `schema_ids`: Extracted IDs of active scaffolding structures.
- `grounding`: Set to `manifest_only` (or `method_only` for student-submitted problems), establishing a formal contract that the LLM is prohibited from incorporating ungrounded external facts.

### 5.4 Step 4: State Commitment & Append-Only Learning Log
- **Durable Served Items:** The served chunk IDs are committed to `learner.served_items`. In subsequent turns, these items incur the `w8_repeat_penalty` (-0.25), preventing repetitive tutor monologues.
- **Learning Log (`rag_store/learning_log.jsonl`):** Every turn writes an append-only JSON record preserving the turn question, need, ranking weights, score breakdown, and manifest.

### 5.5 Step 5: Downstream Realization (Planning, Visuals, and Generation)
- **Response Planning (Phase 8):** Maps evidence to a DAG of pedagogical `Beat`s. Evaluates the `VisualBenefitGate`—visual tools (`{% show_equation %}`, `{% plot_quadratic %}`) are approved only if the learner has a representation gap, asked for a visual, or cognitive load is under 0.70.
- **Response Generation (Phase 9):** Synthesizes spoken tutoring text and screen content using Gemini 2.5 Flash, strictly conditioned on the manifest blocks.

---

## 6. How the Topic is Retrieved for Different Scenarios

The CKG retrieval engine adapts its graph traversal and scoring strategy depending on the conversational and pedagogical context:

### Scenario 1: New Topic Inquiry / Explicit Topic Shift
- **Example:** *"Can we learn about the quadratic formula today?"*
- **Mechanism:**
  1. Utterance Intake generates a 384-dimensional MiniLM embedding.
  2. Perception Layer computes the dot product against `anchor_embeddings.npy` (108 concepts) to select the top candidate.
  3. Grounded Retrieval executes hybrid ranking (BM25 + Dense Gemini embeddings) over the chunks tied to that concept ID.
  4. 8-term reranking prioritizes introductory roles (`definition`, `explanation`).

### Scenario 2: Contextual Clarification / Follow-up
- **Example:** *"I didn't get it, can you explain again?"*, *"What does that mean?"*
- **Mechanism:**
  1. The learner's colloquial words have low lexical overlap with textbook text.
  2. Perception detects `contextual_clarification = True` and **inherits the active concept** from session state (`jemh104__solving_by_factorization`).
  3. Retrieval replaces the query string with the canonical concept name (`concepts[primary]["name"]`) and sets `min_abs_relevance = 0.0`.
  4. If search still fails, `_prior_evidence()` recovers the approved evidence manifest from the immediate previous turn (`ClarificationRecovery.PRIOR_EVIDENCE`), ensuring seamless continuation without generic fallback errors.

### Scenario 3: Contextual Step Confirmation / Progression
- **Example:** *"Yes"*, *"Okay"*, *"Continue"*, *"Haan"*
- **Mechanism:**
  1. Identified as a learning continuation (`contextual_lesson_step = True`).
  2. Retrieval advances the pedagogical ladder within the active concept: moves from `explanation` to `completion_step` or `isomorphic_practice`.

### Scenario 4: Student Stuck on a Problem / Hint Request
- **Example:** *"I'm totally stuck here, what do I do next?"*
- **Mechanism:**
  1. Evaluates the learner's `hint_dependency`.
  2. If `hint_dependency > 0.50`, `w6_hint_penalty` heavily penalizes worked examples (avoiding answer spoon-feeding).
  3. Retrieval traverses the graph to the problem's node and extracts step $k+1$ from its `hint_chain`.
  4. Pulls in the parent `problem_schema` to serve invariant method steps.

### Scenario 5: Misconception Detected or Suspected
- **Example:** Student writes $(x+2)^2 = x^2 + 4$ or claims a quadratic with $D < 0$ has real roots.
- **Mechanism (Probe-First Architecture):**
  1. Graph traverses `has_misconception`.
  2. **If consecutive failures == 0:** The engine serves **only** the `diagnostic_question` from the misconception node (`why_wrong` and `correct_idea` are strictly withheld).
  3. **If diagnostic probe failed (consecutive failures > 0):** The engine transitions to corrective mode, retrieving `why_wrong`, `correct_idea`, and the disambiguating visual diagram from `figure_specs/`.

### Scenario 6: Prerequisite Foundation Gap (Grade 9 Bridge Gate)
- **Example:** Learner struggles with factoring quadratics due to not understanding basic Class 9 algebraic expansion.
- **Mechanism:**
  1. Retrieval inspects incoming `bridges_to` edges from `grade9_concept` nodes.
  2. `should_serve_bridge()` activates if learner mastery $< 0.60$ and ZPD center $< 7.0$.
  3. The engine prepends a Grade 9 `bridge_recap` chunk and `bridge_diagnostic` check to the evidence pack before addressing the Class 10 objective.

### Scenario 7: Knowledge Transfer & Integration (HOPE Framework)
- **Example:** Student has mastered basic trigonometry and needs real-world application or representation linking.
- **Mechanism:**
  1. When `need == "transfer"`, the engine traverses `transfers_to` edges. It serves *near-transfer* if mastery $< 0.70$, and unlocks *far-transfer* if mastery $\ge 0.70$.
  2. When `need == "integrate"`, the engine traverses `integrates_with` edges, pairing algebraic equations with visual coordinate plots to close representation gaps.
  3. Low rolling HOPE scores (Knowledge Integration, Knowledge Transfer, Critical Thinking) apply targeted boosts ($w_7$) to application chunks and CT probes.

### Scenario 8: Conversational Detour / Out-of-Curriculum
- **Example:** *"What is your favorite color?"* or *"Can you do my physics homework?"*
- **Mechanism:**
  1. Perception classifies intent as `SOCIAL` or `OUT_OF_CURRICULUM`.
  2. Grounded Retrieval gracefully abstains.
  3. Interaction Control answers politely and delivers a **Topic Continuation Invitation** (`CONTEXT.md:19-22`) inviting the learner back to the active concept.

---

## 7. The 108 Canonical Concepts of Class 10 NCERT Mathematics

Below is the exhaustive catalog of all **108 Concepts** cataloged in the Curriculum Knowledge Graph, organized by chapter with their calibrated base difficulty ratings (scale 1–10).

```carousel
### Chapters 1 – 4: Number Systems & Algebra
- **Chapter 1: Real Numbers (`jemh101`)**
  1. `[Diff 4]` `jemh101__fundamental_theorem_of_arithmetic`: Fundamental Theorem of Arithmetic
  2. `[Diff 5]` `jemh101__prime_factorization_hcf_lcm`: HCF and LCM using Prime Factorization
  3. `[Diff 5]` `jemh101__hcf_lcm_product_relation`: Relationship between HCF, LCM, and Product of Two Numbers
  4. `[Diff 4]` `jemh101__irrational_numbers_definition`: Definition of Irrational Numbers
  5. `[Diff 6]` `jemh101__proof_by_contradiction_method`: Proof by Contradiction Method
  6. `[Diff 7]` `jemh101__theorem_p_divides_a_squared`: Theorem: If a prime p divides a², then p divides a
  7. `[Diff 7]` `jemh101__proving_irrationality_root_n`: Proving Irrationality of √n (e.g., √2, √3)
  8. `[Diff 7]` `jemh101__proving_irrationality_expressions`: Proving Irrationality of Expressions (e.g., a ± √b, a√b)
- **Chapter 2: Polynomials (`jemh102`)**
  9. `[Diff 2]` `jemh102__polynomial_degree`: Degree of a Polynomial
  10. `[Diff 5]` `jemh102__zero_of_polynomial`: Zero of a Polynomial
  11. `[Diff 5]` `jemh102__linear_zero_geometry`: Geometrical Meaning of Linear Zeroes
  12. `[Diff 5]` `jemh102__quadratic_zero_geometry`: Geometrical Meaning of Quadratic Zeroes
  13. `[Diff 6]` `jemh102__cubic_zero_geometry`: Geometrical Meaning of Cubic Zeroes
  14. `[Diff 6]` `jemh102__quadratic_coefficients`: Zeroes and Coefficients of a Quadratic
  15. `[Diff 7]` `jemh102__cubic_coefficients`: Zeroes and Coefficients of a Cubic
- **Chapter 3: Pair of Linear Equations in Two Variables (`jemh103`)**
  16. `[Diff 5]` `jemh103__pair_linear_equations_intro`: Pair of Linear Equations in Two Variables
  17. `[Diff 5]` `jemh103__graphical_method_solving`: Graphical Method for Solving Linear Equations
  18. `[Diff 5]` `jemh103__system_classification`: Classification of Systems: Consistent, Inconsistent, Dependent
  19. `[Diff 5]` `jemh103__coefficient_ratios_analysis`: Analysis using Coefficient Ratios
  20. `[Diff 6]` `jemh103__substitution_method`: Substitution Method for Solving
  21. `[Diff 6]` `jemh103__elimination_method`: Elimination Method for Solving
- **Chapter 4: Quadratic Equations (`jemh104`)**
  22. `[Diff 4]` `jemh104__quadratic_equation_definition`: Definition and Standard Form of a Quadratic Equation
  23. `[Diff 5]` `jemh104__identifying_quadratic_equations`: Identifying Quadratic Equations
  24. `[Diff 6]` `jemh104__forming_quadratic_equations`: Forming Quadratic Equations from Word Problems
  25. `[Diff 4]` `jemh104__roots_of_quadratic_equation`: Roots of a Quadratic Equation
  26. `[Diff 5]` `jemh104__solving_by_factorization`: Solving Quadratic Equations by Factorization
  27. `[Diff 4]` `jemh104__quadratic_formula`: The Quadratic Formula
  28. `[Diff 5]` `jemh104__discriminant_nature_of_roots`: Discriminant and Nature of Roots
  29. `[Diff 6]` `jemh104__solving_real_world_problems`: Solving Real-World Problems using Quadratic Equations
<!-- slide -->
### Chapters 5 – 8: Sequences, Geometry & Trigonometry
- **Chapter 5: Arithmetic Progressions (`jemh105`)**
  30. `[Diff 3]` `jemh105__ap_definition_identification`: Arithmetic Progression (AP) Definition and Identification
  31. `[Diff 4]` `jemh105__ap_components_general_form`: Components and General Form of an AP
  32. `[Diff 5]` `jemh105__nth_term_formula`: Nth Term of an AP
  33. `[Diff 6]` `jemh105__sum_n_terms_formula`: Sum of N Terms of an AP
  34. `[Diff 4]` `jemh105__arithmetic_mean`: Arithmetic Mean
  35. `[Diff 6]` `jemh105__ap_applications`: Real-world Applications of APs
- **Chapter 6: Similarity of Triangles (`jemh106`)**
  36. `[Diff 4]` `jemh106__similar_figures`: Similar Figures
  37. `[Diff 7]` `jemh106__basic_proportionality_theorem`: Basic Proportionality Theorem (Thales's Theorem)
  38. `[Diff 7]` `jemh106__converse_bpt`: Converse of Basic Proportionality Theorem
  39. `[Diff 5]` `jemh106__triangle_similarity_criteria_intro`: Triangle Similarity Criteria
  40. `[Diff 5]` `jemh106__aaa_similarity`: AAA Similarity Criterion
  41. `[Diff 6]` `jemh106__aa_similarity`: AA Similarity Criterion
  42. `[Diff 5]` `jemh106__sss_similarity`: SSS Similarity Criterion
  43. `[Diff 6]` `jemh106__sas_similarity`: SAS Similarity Criterion
- **Chapter 7: Coordinate Geometry (`jemh107`)**
  44. `[Diff 3]` `jemh107__cartesian_coordinate_system`: Cartesian Coordinate System
  45. `[Diff 5]` `jemh107__distance_formula`: Distance Formula
  46. `[Diff 6]` `jemh107__collinearity_of_points`: Collinearity of Points
  47. `[Diff 5]` `jemh107__geometric_figure_properties`: Properties of Geometric Figures
  48. `[Diff 6]` `jemh107__section_formula`: Section Formula
  49. `[Diff 4]` `jemh107__midpoint_formula`: Midpoint Formula
  50. `[Diff 6]` `jemh107__finding_division_ratio`: Finding Ratio of Division
  51. `[Diff 6]` `jemh107__trisection_of_segment`: Trisection of a Line Segment
- **Chapter 8: Introduction to Trigonometry (`jemh108`)**
  52. `[Diff 5]` `jemh108__intro_trigonometry`: Introduction to Trigonometry and Right-Angled Triangles
  53. `[Diff 5]` `jemh108__fundamental_trig_ratios`: Fundamental Trigonometric Ratios (sin, cos, tan)
  54. `[Diff 7]` `jemh108__reciprocal_quotient_identities`: Reciprocal and Quotient Trigonometric Identities
  55. `[Diff 5]` `jemh108__consistency_trig_ratios`: Consistency of Trigonometric Ratios for Similar Triangles
  56. `[Diff 5]` `jemh108__trig_ratios_specific_angles`: Trigonometric Ratios for Specific Angles (0°, 30°, 45°, 60°, 90°)
  57. `[Diff 7]` `jemh108__pythagorean_trig_identities`: Pythagorean Trigonometric Identities
  58. `[Diff 6]` `jemh108__apply_trig_ratios`: Application of Trigonometric Ratios to Solve Triangles
  59. `[Diff 7]` `jemh108__proving_trig_identities`: Proving and Manipulating Trigonometric Identities
<!-- slide -->
### Chapters 9 – 12: Trigonometry Applications, Circles & Mensuration
- **Chapter 9: Some Applications of Trigonometry (`jemh109`)**
  60. `[Diff 2]` `jemh109__line_of_sight`: Line of Sight
  61. `[Diff 5]` `jemh109__angle_of_elevation`: Angle of Elevation
  62. `[Diff 7]` `jemh109__angle_of_depression`: Angle of Depression
  63. `[Diff 6]` `jemh109__application_trig_ratios`: Application of Trigonometric Ratios
  64. `[Diff 6]` `jemh109__heights_distances_problem_solving`: Problem-Solving in Heights and Distances
- **Chapter 10: Circles (`jemh110`)**
  65. `[Diff 3]` `jemh110__lines_and_circles_definitions`: Relationships between a Line and a Circle
  66. `[Diff 5]` `jemh110__tangent_radius_perpendicularity`: Tangent Perpendicular to Radius at Point of Contact
  67. `[Diff 4]` `jemh110__number_of_tangents_from_a_point`: Number of Tangents from a Point to a Circle
  68. `[Diff 5]` `jemh110__equal_tangent_lengths`: Lengths of Tangents from an External Point
  69. `[Diff 6]` `jemh110__applications_of_tangent_properties`: Applying Tangent Properties to Solve Problems
- **Chapter 11: Areas Related to Circles (`jemh111`)**
  70. `[Diff 4]` `jemh111__sector_segment_definitions`: Definitions of Sector and Segment
  71. `[Diff 4]` `jemh111__sector_arc_formula_derivation`: Derivation of Area of Sector and Length of Arc Formulas
  72. `[Diff 6]` `jemh111__area_of_sector`: Area of a Sector
  73. `[Diff 4]` `jemh111__length_of_arc`: Length of an Arc
  74. `[Diff 7]` `jemh111__triangle_area_calculation`: Area of a Triangle within a Sector
  75. `[Diff 6]` `jemh111__area_of_segment`: Area of a Segment
  76. `[Diff 6]` `jemh111__applications_circle_areas`: Applications of Areas Related to Circles
- **Chapter 12: Surface Areas and Volumes (`jemh112`)**
  77. `[Diff 6]` `jemh112__properties_of_basic_3d_shapes`: Surface Area and Volume of Basic 3D Shapes
  78. `[Diff 5]` `jemh112__decomposition_of_composite_solids`: Decomposition of Composite Solids
  79. `[Diff 6]` `jemh112__surface_area_combined_solids`: Calculating Surface Area of Combined Solids
  80. `[Diff 7]` `jemh112__volume_combined_solids`: Calculating Volume of Combined Solids
  81. `[Diff 7]` `jemh112__real_world_applications`: Real-World Applications of Surface Area and Volume
<!-- slide -->
### Chapters 13 – 16: Statistics, Probability & Appendices
- **Chapter 13: Statistics (`jemh113`)**
  82. `[Diff 5]` `jemh113__grouped_frequency_distribution`: Grouped Frequency Distribution
  83. `[Diff 6]` `jemh113__mean_grouped_data`: Mean of Grouped Data (Direct, Assumed Mean, Step Deviation)
  84. `[Diff 6]` `jemh113__mode_grouped_data`: Mode of Grouped Data
  85. `[Diff 5]` `jemh113__cumulative_frequency`: Cumulative Frequency
  86. `[Diff 6]` `jemh113__median_grouped_data`: Median of Grouped Data
  87. `[Diff 7]` `jemh113__interpreting_measures`: Interpreting Measures of Central Tendency
- **Chapter 14: Probability (`jemh114`)**
  88. `[Diff 5]` `jemh114__random_experiment_equally_likely`: Random Experiments and Equally Likely Outcomes
  89. `[Diff 5]` `jemh114__sample_space_events`: Sample Space and Events
  90. `[Diff 4]` `jemh114__theoretical_probability_formula`: Theoretical Probability Definition and Formula
  91. `[Diff 4]` `jemh114__probability_range`: Range of Probability: Impossible and Sure Events
  92. `[Diff 5]` `jemh114__complementary_events`: Complementary Events
  93. `[Diff 5]` `jemh114__sum_elementary_probabilities`: Sum of Probabilities of All Elementary Events
  94. `[Diff 7]` `jemh114__geometric_probability`: Geometric Probability
- **Appendix 1: Proofs in Mathematics (`jemh1a1`)**
  95. `[Diff 5]` `jemh1a1__mathematical_statement`: Mathematical Statement
  96. `[Diff 4]` `jemh1a1__deductive_reasoning`: Deductive Reasoning
  97. `[Diff 7]` `jemh1a1__conjecture_counterexample`: Conjecture and Counterexample
  98. `[Diff 6]` `jemh1a1__direct_proof`: Direct Proof
  99. `[Diff 4]` `jemh1a1__negation_of_statements`: Negation of Statements
  100. `[Diff 5]` `jemh1a1__conditional_converse`: Conditional Statements and Converses
  101. `[Diff 7]` `jemh1a1__proof_by_contradiction`: Proof by Contradiction
- **Appendix 2: Mathematical Modelling (`jemh1a2`)**
  102. `[Diff 5]` `jemh1a2__mathematical_modelling`: Mathematical Modelling
  103. `[Diff 5]` `jemh1a2__modelling_stages`: Stages of Mathematical Modelling
  104. `[Diff 6]` `jemh1a2__problem_formulation`: Problem Understanding and Formulation
  105. `[Diff 6]` `jemh1a2__solving_model`: Solving the Mathematical Problem
  106. `[Diff 6]` `jemh1a2__interpretation_validation`: Interpreting and Validating the Solution
  107. `[Diff 6]` `jemh1a2__iterative_modelling`: Iterative Nature of Modelling
  108. `[Diff 4]` `jemh1a2__modelling_importance`: Importance and Applications of Mathematical Modelling
```

---

## 8. Summary of Primary Files & Artifact References
1. **Metadata & Ontology:** `server/rag_store/meta.json`, `server/rag_store/graph.json`, `server/rag_store/concepts.json`
2. **Text Chunks & Embeddings:** `server/rag_store/chunks.jsonl`, `server/rag_store/embed_cache_vecs.npy`, `server/models/concept_resolver/anchor_embeddings.npy`
3. **Retrieval Engine & Policies:** `server/query.py`, `server/retrieval/interface.py`, `server/rag_core.py`
4. **Domain Terminology:** `CONTEXT.md`
