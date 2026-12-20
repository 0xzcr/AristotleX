# Lesson 29: LLMOps: observability, caching, cost, and evals in CI

> Modules: M21 · Roadmap: Phase 1 (trace logging), Phase 7 (caching, cost dashboard, CI evals) · Owner: Thread 3 (Mind)

A demo works once. A product keeps working while you change prompts, models, data and code every week. LLMOps is the set of practices that makes that possible.

---

## 1. Tracing: see every step

A single AristotleX turn has many stages. Record each one as a **span** in a **trace**:

```
turn 8f2a  (1,940 ms, 0.031 USD)
 ├─ rewrite_query        210 ms   in 900 tok / out 40 tok
 ├─ retrieve (hybrid)     35 ms   bm25: 100, dense: 100 → rrf → 50
 ├─ rerank               180 ms   50 → 8   top ids: NE-1097b22, NE-1098a16, ...
 ├─ llm (answer)       1,480 ms   in 7,200 (cached 4,100) / out 380   stop: end_turn
 └─ verify_citations      3 ms   3 cited, 0 invalid
```

With traces, "why was this answer bad?" becomes answerable in a minute: wrong rewrite? missing passage? ignored passage? **OpenTelemetry** is the standard format, with
semantic conventions for generative-AI spans. Many LLM observability tools read it.

**Privacy:** traces contain user text. Redact personal data, restrict access, and set retention limits.

## 2. Versioning everything that changes behavior

Prompts, tool descriptions, model ids, retrieval config, corpus version, and eval set version. Put a **version tag** on every trace, so a quality change can be tied to the change that caused it.
**Pin exact model ids**, and re-run the evals before moving to a new model version.

## 3. Caching layers

| Cache | What it reuses | Risk |
|---|---|---|
| **Prompt cache** (provider) | the computation for an identical prompt prefix | none to quality. Keep the prefix stable |
| **Exact response cache** | the full answer for an identical request | stale after prompt or corpus changes. Key the cache on versions |
| **Semantic cache** | an answer for a *similar* question | **dangerous for philosophy**: "Is virtue a mean?" and "Is every virtue a mean?" are similar and need different answers |
| **Retrieval cache** | search results for a query | stale after re-indexing |

## 4. Cost and latency budgets

Track **cost per turn and per conversation**, broken down by stage (Lesson 04's formula, applied per span). Set **latency budgets** per stage that add up to your target
(e.g. TTFT ≤ 1.5 s: retrieval 100 ms, reranking 200 ms, LLM TTFT 800 ms, overhead 400 ms). Alert when p95 goes over budget.

## 5. Evals in CI

Every pull request that touches prompts, retrieval or model config runs:
1. **Unit tests** (fast, deterministic).
2. **The eval suite:** retrieval metrics, faithfulness, citations, persona, the red-team regression set.
3. **Thresholds:** fail the build if a metric drops beyond its noise band (Lesson 08's bootstrap gives you the band).

Handle non-determinism: run noisy items several times, compare against a stored baseline, and use the Batch API and caching to keep eval costs down. Keep evals **versioned with the code**.

## 6. Online signals

Offline evals miss what real users do. Collect: thumbs up/down with an optional reason, citation click-through, conversation length, "regenerate" rate, and abandonment.
Sample real conversations (with consent) for **weekly error analysis** (Lesson 10). Each new failure type becomes an eval case.

## 7. A/B tests

To compare two prompts or models on real traffic: randomize users (not requests) to variants, decide on the metric and sample size **before** starting, and run long enough
to cover normal variation. Offline evals filter candidates, and A/B tests decide.

## 8. Drift and incidents

Things change underneath you: provider model updates, corpus additions, user behavior. Watch the metrics over time. When quality drops: check the traces, find the version change,
roll back the prompt or config (which is why they're versioned), add a regression test, and write a short postmortem.

## In AristotleX

Phase 1: trace logging of every turn (query, passages, prompt, answer, tokens, latency). Phase 7: prompt caching, response caching, a cost dashboard, and CI running tests + evals on every PR with regression thresholds.

## Trade-offs

- **Logging everything vs. privacy and storage:** log enough to debug, redact the rest, and expire it.
- **Strict CI thresholds vs. velocity:** too strict and noise blocks every PR, too loose and regressions ship. Base the thresholds on measured noise.

## Beyond our scope

- **Feature stores and model registries** from classic MLOps.
- **Canary deployments and progressive rollouts** for model changes.
- **Guardrail services** that run classifiers on all traffic in real time.

## Read

1. Chip Huyen, *AI Engineering* (O'Reilly, 2025): the chapters on evaluation and on building the system architecture.
2. Eugene Yan, *Patterns for Building LLM-based Systems & Products* (eugeneyan.com).
3. Sculley et al., 2015, *Hidden Technical Debt in Machine Learning Systems* (NeurIPS).
4. Shankar et al., 2022, *Operationalizing Machine Learning: An Interview Study*, arXiv:2209.09125.
5. Shankar et al., 2024, *Who Validates the Validators? Aligning LLM-Assisted Evaluation of LLM Outputs with Human Preferences*, arXiv:2404.12272.
6. OpenTelemetry docs: *Semantic conventions for generative AI*.

## Assessment

**Concepts**
1. A user reports a wrong citation from yesterday. Walk through how traces let you find the cause.
2. Why is semantic caching risky for AristotleX specifically? Give two near-identical questions that need different answers.
3. How do you set a CI threshold for faithfulness that isn't constantly broken by noise?
4. The provider releases a new model version. What's your process before switching?

**Code**: Write `learning/exercises/ex29_trace.py`: a context manager `span(name, trace)` that records start/end times and arbitrary attributes into a nested trace dict, plus
`summarize(trace)` that returns the total latency and the slowest span. Tests: nested spans; an exception inside a span is still recorded with an error flag and re-raised.

**Design**: Design the AristotleX ops dashboard: 8 charts or numbers, why each matters, and which one would page you at 3 a.m.
