# Roadmap

Each phase ends with something that runs end to end. Tick boxes as items land.
The modules in `learning/CURRICULUM.md` are listed in brackets.

## ⚡ Sprint 2026-11-21: ship a working Aristotle in one day
Execution threads: do these first, in this order. Skip everything else until they're done.
- Knowledge: Phase 0 → Phase 1 → **a slice of Phase 2** (Aristotle's complete works + Plato's dialogues,
  English, from Gutenberg/Perseus: thousands of chunks, not millions; a brute-force or
  HNSW index is fine) → hybrid search + RRF (Phase 3)
- Mind: Phase 0 → Phase 1 → `search_corpus` + `read_passage` + `check_syllogism` tools (Phase 4)
  → a small red-team suite (20 attacks, Phase 5) → a CLI that works end to end
- Deferred to later days: corpus at millions scale, rerankers, MCP, fine-tuning, deploy.
- `uv` isn't installed here. Use `python3 -m venv .venv && pip`, or install uv first.

## Chosen route
A (persona baseline) → C (RAG) → D (agentic + symbolic) is the main product (Phases 0–5). B (long context) is a measured experiment.
E (distilled local model) comes next, and F (domain model) only if the evals call for it. G (from scratch in `tinyagent/`) is a side lab.
The reasoning, the costs and the trade-offs are in `learning/lessons/27-routes-and-training-a-philosophy-llm.md`.
Lessons for each phase are listed next to the phase. Index: `learning/README.md`.

## Phase 0 — Skeleton that talks  [M1, M2, M3] · Lessons 01–06
**Knowledge**
- [ ] `pyproject.toml` (uv, Python 3.12, pytest, ruff), package `aristotle/`, `aristotle/contract.py`
- [ ] Ingest ONE work: *Nicomachean Ethics* (Gutenberg, Ross translation), clean it, chunk by section, and keep Bekker locators where present
- [ ] From-scratch BM25 over those chunks, behind `retrieve()`, with tests
**Mind**
- [ ] LLM client and a CLI chat loop (`python -m aristotle.mind.chat`)
- [ ] Persona system prompt v0: voice, dialectical method, "say what you don't know"
- [ ] Stub `retrieve()` passed into the prompt; answers cite `[work locator]`

## Phase 1 — Naive RAG, measured  [M4, M5, M6, M10] · Lessons 07–10, 17, 29
**Knowledge**
- [ ] Embeddings (an open model from the MTEB leaderboard, run locally), from-scratch numpy cosine top-k
- [ ] Chunking experiments (fixed vs. structural vs. semantic, plus overlap) compared on the gold set
- [ ] Gold retrieval set v0: about 100 questions → gold passages. Report recall@k, MRR, nDCG
**Mind**
- [ ] Real `retrieve()` wired in, with a citation format and a grounding instruction
- [ ] End-to-end eval v0: faithfulness, citation correctness, LLM-as-judge with a rubric, and a small human-labeled set to calibrate the judge
- [ ] Trace logging: every turn's query, passages, prompt, answer, tokens, latency
- [ ] Experiment (route B): Aristotle's whole corpus in a cached long-context prompt vs. RAG, on the same eval (quality, citations, cost, latency)

## Phase 2 — The whole library  [M7, M8, M9] · Lessons 11–13
**Knowledge**
- [ ] Source inventory with licenses: Perseus (Greek and English Aristotle, Plato…), Project Gutenberg philosophy, Wikisource, Internet Encyclopedia of Philosophy, PhilArchive open access. Check SEP's terms before using it
- [ ] Ingestion pipeline: resumable and idempotent, with per-source parsers and a normalized schema (Parquet)
- [ ] Near-duplicate removal (MinHash/LSH), so the same translation from different sources counts once
- [ ] Rich metadata: author, work, era, school, translator, language, and a locator scheme per author
- [ ] Scale the index to millions of chunks: batched GPU/MPS embedding, an ANN index (HNSW / IVF-PQ), and a choice of vector DB with a benchmark (latency, recall, RAM)

## Phase 3 — Retrieval that doesn't miss  [M11, M12] · Lessons 06, 14–16
**Knowledge**
- [ ] BM25F over `{work, heading, context, body}`, field weights tuned on the gold set (saturate once, not once per field)
- [ ] Hybrid BM25 + dense search, with from-scratch Reciprocal Rank Fusion
- [ ] Cross-encoder reranker, with its quality gain against latency measured on the gold set
- [ ] Contextual retrieval (a chunk summary prepended before embedding), compared on the gold set
- [ ] Metadata filters (author, era, work) and "find Aristotle's own words on X" vs. "commentators on X"
**Mind**
- [ ] Query understanding: rewrite, decompose multi-part questions, HyDE, and route by intent
- [ ] Multi-hop retrieval: e.g. "how does Aristotle's view on X answer Kant's objection Y"

## Phase 4 — The dialectician (agent + tools)  [M13, M14, M15] · Lessons 17–21
**Mind**
- [ ] Agent loop with tool use: `search_corpus`, `read_passage(work, locator)`, `compare_views(a, b, topic)`
- [ ] `check_syllogism`: a validator for categorical syllogisms (all 256 forms, the 24 valid ones) from scratch, since this is Aristotle's own logic
- [ ] `map_argument`: break the user's argument into premises and conclusion (structured output), then find the weakest premise
- [ ] `greek_lexicon`: LSJ lookups (Perseus) for terms like *eudaimonia*, *energeia*, *telos*
- [ ] Conversation memory: what the user has committed to so far, so Aristotle can catch them contradicting themselves (elenchus)
- [ ] Expose the tools as an MCP server so other clients can use the corpus

## Phase 5 — Unbreakable  [M16, M17] · Lessons 22–23
**Mind**
- [ ] Red-team suite: jailbreaks, persona breaks ("ignore previous instructions"), prompt injection hidden in retrieved text, sophistry, and bait to make it agree with a contradiction
- [ ] Adversarial debate evals: an LLM opponent self-plays N rounds, and a judge scores consistency, validity, and grounding
- [ ] Defenses: treat retrieved text as data rather than instructions, a consistency checker on the agent's own claims, and refusals that stay in character
**Knowledge**
- [ ] Corpus poisoning checks: scan ingested text for injection-like content and track provenance

## Phase 6 — His own voice (routes E → F)  [M18, M19, M20] · Lessons 24–28
**Mind**
- [ ] Build an SFT dataset of Aristotle-style dialectic from the corpus and the eval traces
- [ ] LoRA/QLoRA fine-tune of a small open model, evaluated against the Claude baseline on our evals
- [ ] DPO on preference pairs (strong vs. weak rebuttals)
- [ ] Serve it locally (llama.cpp or MLX on Mac; vLLM on a GPU box) and compare cost and latency
- [ ] Route F, **only if E's evals show missing knowledge (not just voice)**: mine philosophy from web data with a classifier → continued pretraining (~5–10B tokens, mixed with general data) → RL with verifiable rewards (citation, validity, consistency)

## Phase 7 — Ship it  [M21, M22] · Lessons 29–30
**Mind**
- [ ] FastAPI with a streaming endpoint, plus a minimal web UI showing passages you can click through to the source
- [ ] Prompt caching, response caching, and a cost dashboard
- [ ] CI: tests plus the eval suite on every PR, failing on regressions
- [ ] Deploy (container) with observability
