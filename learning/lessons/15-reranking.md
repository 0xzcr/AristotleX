# Lesson 15: Reranking and late interaction

> Modules: M11 · Roadmap: Phase 3 (cross-encoder reranker, gain vs. latency measured) · Owner: Thread 2 (Knowledge)

First-stage retrieval is built for **recall at speed**: get the right passage somewhere into the top 50–100. Reranking is built for
**precision**: put the best 8 at the top, where the LLM (and its attention) can use them.

---

## 1. The retrieve-then-rerank funnel

```
corpus (millions) ─► hybrid retrieval: top 100 in ~20 ms ─► reranker: top 8 in ~100–300 ms ─► LLM
```

Each stage is more expensive per item and sees fewer items. That's the standard architecture of search engines, and of serious RAG.

## 2. Cross-encoders

A cross-encoder takes **query and passage together** as one input (`[CLS] query [SEP] passage`) and outputs a relevance score.
Because every query token can attend to every passage token, it captures interactions a bi-encoder can't: negation, which
philosopher holds which view, whether the passage *answers* the question or just mentions its words.

- **Accuracy:** consistently better than bi-encoders on reranking (monoBERT, Nogueira & Cho, 2019).
- **Cost:** one forward pass per (query, candidate) pair. 100 candidates = 100 passes per query. Fine on a GPU, slow on a CPU.
- **Options:** open rerankers (BGE-reranker, ms-marco cross-encoders, etc.) run locally, or hosted rerank APIs.

## 3. LLM rerankers

Ask an LLM to order the candidates directly:
- **Pointwise:** "rate the relevance of this passage 0–3", once per passage.
- **Listwise:** "here are 20 passages, list the ids from most to least relevant" (RankGPT). It sees the passages side by side and can compare them.

Very strong at judging relevance, especially for subtle philosophical questions, but slower and pricier. **Position bias** applies (Lesson 10),
so use sliding windows and shuffling.

## 4. Late interaction: ColBERT

A middle ground between a bi-encoder (one vector per text) and a cross-encoder (full joint attention):
- Store **one vector per token** for every passage (precomputed offline).
- Score with **MaxSim**: for each query token, take its best-matching passage token, and add these up:

$$
s(q,d)=\sum_{i\in q}\max_{j\in d}\; q_i^\top d_j
$$

It captures token-level matching almost like a cross-encoder while keeping passages precomputed. The cost: **storage** (hundreds of vectors per passage),
which ColBERTv2's compression reduces greatly.

## 5. Measuring a reranker

Fix the candidate pool (e.g. hybrid top 100) and compare **nDCG@8 and MRR before vs. after reranking**. Recall@100 doesn't change,
since reranking can't add new candidates. Also record the **added p95 latency** and decide whether the gain is worth it against your latency budget.

Sanity check: the reranker can only help if the right passage is in the pool. If recall@100 is low, fix first-stage retrieval first.

## 6. Picking pool size and output size

- Pool too small: the reranker can't fix what retrieval missed.
- Pool too large: latency grows linearly, with diminishing returns.
- Typical: rerank 50–100, keep 5–10. Tune both on the end-to-end eval.

## In AristotleX

Phase 3: a cross-encoder reranker measured on the gold set for **quality gained vs. latency added**. A good place for an LLM listwise reranker
experiment too, since philosophical relevance is subtle.

## Trade-offs

- **Cross-encoder vs. LLM reranker:** cheaper and faster vs. smarter and more expensive.
- **Reranking vs. better first-stage retrieval:** reranking can't recover what wasn't retrieved. It's a precision tool, not a recall tool.

## Beyond our scope

- **Distilling an LLM reranker into a small cross-encoder** using the LLM's judgments as training labels.
- **Multi-stage cascades** with early exits for easy queries.

## Read

1. Nogueira & Cho, 2019, *Passage Re-ranking with BERT*, arXiv:1901.04085.
2. Khattab & Zaharia, 2020, *ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT*, arXiv:2004.12832.
3. Santhanam et al., 2021, *ColBERTv2: Effective and Efficient Retrieval via Lightweight Late Interaction*, arXiv:2112.01488.
4. Sun et al., 2023, *Is ChatGPT Good at Search? Investigating Large Language Models as Re-Ranking Agents* (RankGPT), arXiv:2304.09542.

## Assessment

**Concepts**
1. Why can a cross-encoder catch "Plato argues X, which Aristotle rejects" when a bi-encoder can't?
2. Your reranker raises nDCG@8 but leaves recall@100 unchanged. Why is that expected?
3. Explain MaxSim and why ColBERT stores more data than a bi-encoder.
4. Recall@100 is 0.70. Should you add a reranker first or fix retrieval? Why?

**Code**: Write `learning/exercises/ex15_rerank.py` with `rerank(query, candidates, score_fn, keep)` and `maxsim(q_vecs, d_vecs)` in numpy.
Test: rerank keeps exactly `keep` items, sorted by score; maxsim equals a hand-computed 2×3 example.

**Design**: Your latency budget is 1.5 s to first token in total, and the LLM's time to first token is about 800 ms. How much time can retrieval + reranking use, and how would you split it? What do you do if the reranker doesn't fit?
