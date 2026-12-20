# Lesson 14: Hybrid search and rank fusion

> Modules: M11 · Roadmap: Phase 3 (hybrid BM25 + dense, from-scratch RRF) · Owner: Thread 2 (Knowledge)

BM25 catches exact terms (Bekker numbers, names, "Nicomachean"). Dense search catches meaning ("a good life" ↔ *eudaimonia*).
Each misses what the other finds. **Hybrid search runs both and merges the results.**

---

## 1. Why merging is hard

BM25 scores are unbounded (0 to ~30). Cosine scores sit in about [0.2, 0.9]. Adding them directly lets BM25 dominate.
Normalizing helps, but each normalization has failure modes:

| Normalization | Formula | Problem |
|---|---|---|
| min-max | $(s-\min)/(\max-\min)$ per query | one outlier squashes everything else. The top result always gets 1 even if it's bad |
| z-score | $(s-\mu)/\sigma$ per query | assumes roughly normal score distributions |

## 2. Reciprocal Rank Fusion (RRF)

Ignore scores and use **ranks** only:

$$
\text{RRF}(d)=\sum_{r\in\text{rankers}}\frac{1}{k+\text{rank}_r(d)}
\qquad (k \approx 60)
$$

A document missing from a ranker's list contributes 0 from that ranker.

**Worked example** ($k = 60$):
- Passage X: rank 1 in BM25, rank 5 in dense → $1/61 + 1/65 \approx 0.01639 + 0.01538 = 0.03178$
- Passage Y: rank 3 in both → $2/63 \approx 0.03175$
- Passage Z: rank 2 in dense only → $1/62 \approx 0.01613$

X edges out Y, and both beat Z. Being found by **both** rankers is strongly rewarded. That's exactly the robustness you want.

Why $k = 60$? It damps the advantage of the very top ranks, so one ranker's #1 can't single-handedly dominate. It comes from
Cormack et al.'s experiments and works well without tuning, which is RRF's main selling point.

## 3. Weighted fusion (convex combination)

$$
s(d) = \alpha \cdot \tilde{s}_{dense}(d) + (1-\alpha)\cdot\tilde{s}_{bm25}(d)
$$

with normalized scores $\tilde{s}$. With a small tuning set, a tuned $\alpha$ can beat RRF, because it uses score *magnitudes* (how much
better #1 is than #2), which RRF throws away. Bruch et al. analyze this trade-off in detail.

**Recommendation:** start with RRF (no tuning, hard to get wrong). Try a convex combination once the gold set is big enough to tune $\alpha$
on dev and confirm on test.

## 4. Practical details

- **Candidate depth:** fuse the top 50–100 from each ranker, not the top 8. Fusion needs overlap to work.
- **Deduplicate by passage id** before fusing (the same chunk from both lists counts once, with both ranks).
- **Weighted RRF:** multiply each ranker's term by a weight if one is reliably better for some query types.
- **Query-dependent routing:** a query that is just a Bekker number ("1094a1") should go straight to an exact lookup, not search at all (Lesson 16).

## 5. Where hybrid sits in the full pipeline

```
query ─► BM25F top 100 ─┐
       └► dense top 100 ─┴► RRF ─► top 50 ─► reranker (Lesson 15) ─► top 8 ─► prompt
```

## In AristotleX

Phase 3: hybrid BM25 + dense with a **from-scratch RRF** (it's 10 lines), measured on the gold set against each ranker alone. Expect the
biggest gains on paraphrased questions and on queries mixing names with concepts ("Aquinas on Aristotle's prime mover").

## Trade-offs

- **RRF vs. convex combination:** robustness and zero tuning vs. potentially higher quality with tuning data.
- **Two systems vs. one:** running BM25 and vector search separately is flexible. Engines with both (Elasticsearch/OpenSearch, Vespa, some vector DBs) are simpler to operate.

## Beyond our scope

- **Learning to rank** (LambdaMART and others): learn a fusion function from many features (BM25, cosine, recency, field matches) using click or label data.
- **Fusion of more than two rankers**: SPLADE + BM25 + dense + a ColBERT pass.

## Read

1. Cormack, Clarke & Büttcher, 2009, *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods* (SIGIR).
2. Bruch, Gai & Ingber, 2022, *An Analysis of Fusion Functions for Hybrid Retrieval*, arXiv:2210.11934.
3. Lin et al., 2021, *Pyserini: A Python Toolkit for Reproducible IR Research*: good hybrid baselines and code to read.

## Assessment

**Concepts**
1. Why does min-max normalization reward a bad top result? Construct an example.
2. Compute the RRF scores ($k = 60$) for: BM25 = [A, B, C, D], dense = [C, E, A, F]. What's the fused order?
3. Why fuse the top 100 from each ranker instead of the top 8?
4. When might a convex combination beat RRF?

**Code**: Write `learning/exercises/ex14_rrf.py` with `rrf(rankings: list[list[str]], k=60, weights=None) -> list[tuple[str, float]]`.
Tests: Q2 above; a doc in only one list still appears; ties break deterministically (e.g. by best single rank, then id).

**Design**: Name three AristotleX query types and predict, for each, whether BM25, dense or hybrid wins, and why. How would you check your predictions?
