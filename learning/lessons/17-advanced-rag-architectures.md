# Lesson 17: Advanced RAG architectures, and long context vs. RAG

> Modules: M12 · Roadmap: background for Phases 3–4. Includes the "route B" experiment (long context vs. RAG)

Plain RAG (retrieve top-k → generate) answers *local* questions well: "what does Aristotle say about X?". It struggles with
*global* questions ("what are the main tensions across the Aristotelian corpus?"), with questions that need several steps, and when
retrieval silently fails. These architectures address those gaps.

---

## 1. GraphRAG: knowledge graphs plus summaries

1. An LLM extracts **entities and relations** from every chunk (thinkers, concepts, works, "X criticizes Y", "X influenced Y").
2. Build a graph and detect **communities** (clusters of tightly linked entities).
3. Pre-write a **summary for each community** at several levels.
4. Global questions are answered from the community summaries (map-reduce). Local questions still use chunks plus their graph neighborhood.

For philosophy this is natural: influence, criticism and concept lineage *are* a graph (Plato → Aristotle → Aquinas; *eudaimonia* → Stoic *apatheia*).
The cost: an expensive indexing step (LLM calls over the whole corpus) and errors in the extracted graph.

## 2. RAPTOR: a tree of summaries

Cluster chunks, summarize each cluster, cluster the summaries, summarize again… up to a root. Retrieve from **all levels**, so "what is the
overall argument of NE Book I?" matches a high-level summary while "what is the function argument?" matches a leaf.

## 3. Self-RAG: deciding when to retrieve

A model trained to emit special reflection tokens: *should I retrieve now? is this passage relevant? is my sentence supported?*
It retrieves only when needed and critiques its own output. The idea transfers without training: let the agent decide when to search (Lesson 18),
and add a self-check step.

## 4. Corrective RAG (CRAG)

A lightweight evaluator grades retrieval quality. **Correct** → proceed. **Ambiguous** → refine and add sources. **Incorrect** → discard and fall back
(e.g. web search, or abstention). It formalizes the "detect weak retrieval" path from Lesson 09.

## 5. Agentic RAG

The LLM controls retrieval as a tool: it issues queries, reads, decides what's missing, and searches again, possibly over several indexes and tools.
It handles multi-hop and comparison questions best, at the cost of latency and harder evaluation. **AristotleX Phase 4 is agentic RAG.**

## 6. Long context vs. RAG: the "route B" experiment

Context windows are now in the millions of tokens. For a **fixed, modest corpus** (Aristotle alone), you could skip retrieval and put
everything in a cached prompt. Questions to answer **with data**:

| | Long context (cached) | RAG |
|---|---|---|
| Recall | everything is "retrieved", but attention is uneven (lost in the middle) | limited by retrieval quality |
| Citations | the model must locate passages itself | passages come with ids and locators |
| Cost per question | large, even with caching | small |
| Latency | long prefill (lower with a cache hit) | retrieval + a short prompt |
| Scales to "millions of materials"? | no | yes |

**The experiment:** count the tokens in Aristotle's corpus (with the provider's token-counting endpoint), and run the same eval questions through
(a) a cached full-corpus prompt and (b) RAG. Compare faithfulness, citation accuracy, cost and latency. A hybrid often wins: RAG for most queries,
long context for questions spanning a whole work.

## 7. Choosing

| Symptom | Architecture |
|---|---|
| global "themes across the corpus" questions fail | GraphRAG or RAPTOR summaries |
| multi-hop and comparison questions fail | decomposition or agentic RAG |
| confident answers on bad retrieval | CRAG-style evaluator + abstention |
| small fixed corpus, high-value questions | long context + caching |

Add complexity **only when error analysis shows the symptom**.

## In AristotleX

Phases 3–4 cover decomposition, multi-hop and agentic RAG. A thinker/concept graph is a strong Phase 4+ extension (and pairs with the argument graphs in Lesson 19).
The long context vs. RAG comparison is the recommended Phase 1 benchmark.

## Trade-offs

- **Indexing-time intelligence (GraphRAG, RAPTOR) vs. query-time intelligence (agents):** the first pays once and answers fast. The second adapts to each question but pays on every query.
- **Sophistication vs. debuggability:** every layer is another place for silent failure. Keep an eval for each component.

## Beyond our scope

- **Memory-augmented models** and **retrieval inside pretraining** (RETRO-style architectures).
- **Structured RAG over SQL/tables** (text-to-SQL).

## Read

1. Edge et al., 2024, *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*, arXiv:2404.16130.
2. Sarthi et al., 2024, *RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval*, arXiv:2401.18059.
3. Asai et al., 2023, *Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection*, arXiv:2310.11511.
4. Yan et al., 2024, *Corrective Retrieval Augmented Generation*, arXiv:2401.15884.
5. Liu et al., 2023, *Lost in the Middle*, arXiv:2307.03172: the core limitation of long context.

## Assessment

**Concepts**
1. Why does plain top-k RAG fail on "what are the central tensions in Aristotle's ethics?"
2. Compare GraphRAG and RAPTOR: what does each precompute, and which question types does each serve?
3. What signal would a CRAG-style evaluator use, and what should AristotleX do when retrieval is graded "incorrect"?
4. Design the metrics table for the long context vs. RAG experiment.

**Code**: Write `learning/exercises/ex17_graph.py`: given a list of `(thinker, relation, thinker)` triples (e.g. influence, criticism), build an adjacency structure
and implement `lineage(a, b)`, a shortest influence path (BFS). Test on a 10-thinker toy graph from Thales to Aquinas.

**Design**: Sketch a philosophy knowledge graph schema for AristotleX: node types, edge types, what an LLM extracts per chunk, and how you'd check extraction quality.
