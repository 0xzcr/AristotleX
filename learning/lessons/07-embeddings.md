# Lesson 07: Embeddings

> Modules: M4 · Roadmap: Phase 1 (embeddings + cosine top-k) · Owner: Thread 2 (Knowledge)
> Builds on Lesson 00 §6.

---

## 1. The idea

An embedding model maps text to a vector $e \in \mathbb{R}^d$ such that **closeness in vector space ≈ closeness
in meaning**. Then "Is a good life just a pleasant one?" lands near passages about *eudaimonia* and *hēdonē*,
even with zero words in common. That's what BM25 can't do.

## 2. A short history

| Era | Method | Limitation |
|---|---|---|
| 2013 | **word2vec** (predict neighbors → word vectors) | one vector per word, regardless of context |
| 2018 | **BERT** (contextual token vectors) | not trained to make whole sentences comparable |
| 2019 | **Sentence-BERT** (siamese fine-tuning for sentence similarity) | the first practical sentence embeddings |
| 2020 | **DPR** (question/passage bi-encoder for retrieval) | dense retrieval beats BM25 on open-domain QA |
| 2022+ | **E5, BGE, GTE, …** (large-scale contrastive pretraining) | today's open models |

## 3. How they're trained: contrastive learning

Take pairs (query, relevant passage). Train the model so the matching pair scores higher than all the other
passages in the batch (**in-batch negatives**). The standard loss, **InfoNCE**:

$$
\mathcal{L} = -\log\frac{\exp(\text{sim}(q,p^+)/\tau)}{\sum_{j}\exp(\text{sim}(q,p_j)/\tau)}
$$

$\tau$ is a temperature. **Hard negatives** (passages that look relevant but aren't, e.g. a passage about
pleasure in Plato's *Philebus* when the question is about Aristotle's view) teach the finest distinctions.
They're the most valuable training data if you ever fine-tune an embedder.

## 4. Bi-encoders vs. cross-encoders

| | Bi-encoder (embeddings) | Cross-encoder (reranker) |
|---|---|---|
| Input | query and passage encoded **separately** | query + passage encoded **together** |
| Precompute passages? | yes, once, offline | no, everything at query time |
| Speed | search millions in milliseconds | about one model call per candidate |
| Accuracy | good | better: it sees how query and passage words interact |
| Role | **first-stage retrieval** | **second-stage reranking** (Lesson 15) |

## 5. Similarity

- **Cosine** $= \frac{a\cdot b}{\|a\|\|b\|}$. If you **L2-normalize** all vectors once, cosine equals the plain
  dot product, which is faster and what ANN indexes expect.
- Use the similarity the model was trained with (most say cosine).
- Raw similarity values aren't calibrated: 0.82 isn't "82% relevant", and thresholds differ by model.

## 6. Practical details that bite

- **Query/passage prefixes.** Some models (the E5 family) expect inputs like `query: …` and `passage: …`.
  Leave them out and quality drops silently. Read the model card.
- **Max input length.** Text past the limit is **truncated silently**. Make sure chunks fit.
- **Memory.** 1M chunks × 768 dims × 4 bytes (float32) ≈ **3 GB**. At 10M that's 30 GB, which is why
  quantization and Matryoshka exist (below and Lesson 13).
- **Re-embedding cost.** Changing the model means re-embedding the whole corpus. Store the model name and version with the vectors.
- **Batch it.** Embed in batches on the GPU (or MPS on your Mac). It's often 10–50× faster than one at a time.

## 7. Matryoshka embeddings

Matryoshka Representation Learning trains the model so the **first k dimensions are a valid embedding on their own**.
You can truncate 1024 dims to 256 for a 4× smaller index with modest quality loss, or search with short vectors
and rescore with full ones.

## 8. Choosing a model

1. Start from the **MTEB leaderboard**, but filter to the **retrieval** task, your language, and a size you can run.
2. **Benchmark on *your* gold set.** Leaderboards measure general web and QA retrieval, not philosophy translated in 1900.
3. Consider **multilingual** models if you'll index Greek originals (e.g. multilingual E5, BGE-M3).
4. Local open model vs. API embeddings: local is free per query, private and reproducible. APIs are zero-ops and often stronger.

## 9. Fine-tuning an embedder (later)

Philosophy has jargon and archaic translation styles that general models handle poorly. With a few thousand
(question, passage) pairs (they can be synthetic: generate questions from passages, Lesson 08), fine-tuning an
embedder with contrastive loss and hard negatives often brings larger retrieval gains than switching to a bigger model.

## In AristotleX

Phase 1: choose an open model from MTEB, run it locally, build the from-scratch numpy cosine top-k, and measure recall@k on
the gold set against BM25. **Expect each to win on different questions.** That's the motivation for hybrid search (Lesson 13).

## Trade-offs

- **Dimension:** higher usually means better quality but more memory and latency. Matryoshka lets you pick at query time.
- **General vs. domain-tuned:** fine-tuning wins on your domain, but it's a model you now have to maintain and re-embed with.

## Beyond our scope

- **Instruction-tuned embedders** that take a task description ("Represent this philosophy question for retrieving passages").
- **LLM-based embedders** (decoder models turned into embedders): strong, but big.

## Read

1. Mikolov et al., 2013, *Efficient Estimation of Word Representations in Vector Space* (word2vec), arXiv:1301.3781.
2. Reimers & Gurevych, 2019, *Sentence-BERT*, arXiv:1908.10084.
3. Karpukhin et al., 2020, *Dense Passage Retrieval for Open-Domain Question Answering*, arXiv:2004.04906.
4. Wang et al., 2022, *Text Embeddings by Weakly-Supervised Contrastive Pre-training* (E5), arXiv:2212.03533.
5. Kusupati et al., 2022, *Matryoshka Representation Learning*, arXiv:2205.13147.
6. Muennighoff et al., 2022, *MTEB: Massive Text Embedding Benchmark*, arXiv:2210.07316.
7. van den Oord et al., 2018, *Representation Learning with Contrastive Predictive Coding* (InfoNCE), arXiv:1807.03748.

## Assessment

**Concepts**
1. Why can't a cross-encoder be used for first-stage retrieval over millions of chunks?
2. Explain in-batch negatives. Why do hard negatives help more than random ones?
3. Your model card says "prefix queries with `query: `" and you forgot. What happens, and how would your eval show it?
4. You switch embedding models mid-project. What must happen to the index, and what metadata would have made it easier?

**Code**: Write `learning/exercises/ex07_dense.py` with `top_k(query_vec, matrix, k)` using numpy: normalize once, compute dot products,
and return indices sorted by score using `argpartition` (not a full sort). Test: matches a brute-force sorted cosine on random data, and handles k larger than N.

**Design**: 10M chunks at 1024 dims. Compute float32 memory. Then propose two ways to make it fit in 16 GB of RAM, with each one's quality cost.
