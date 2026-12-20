# Lesson 08: Retrieval evaluation and gold sets

> Modules: M10 · Roadmap: Phase 1 (gold set v0: about 100 questions) · Owner: Thread 2 (Knowledge)

**If the right passage never reaches the prompt, no LLM can save the answer.** So retrieval gets measured
on its own, before generation, with numbers.

---

## 1. The gold set

A list of questions, each with the passage ids that answer them:

```json
{"qid": "q017", "question": "Why does Aristotle say happiness is self-sufficient?",
 "relevant": ["NE-1097b6-21"], "type": "primary", "difficulty": "easy"}
```

Ways to build one:
1. **By hand**: you write questions and find the passages. Highest quality, slowest. Do at least 30 this way.
2. **Synthetic**: an LLM reads a passage and writes questions it answers. Fast and scalable.
   **Trap:** synthetic questions copy the passage's wording, so BM25 looks unrealistically good. Ask
   the generator to paraphrase and use modern vocabulary, and check samples by hand.
3. **From real usage**: log real user questions (with consent) and label them later. The most realistic source.

Cover the **question types you care about**: factual ("what does he say at…"), conceptual ("is a good life
just pleasant?"), comparative ("Aristotle vs. Plato on the Forms"), multi-hop, and ones the corpus **can't**
answer (to test abstention later).

## 2. The metrics

Let the system return a ranked list. For one query:

- **Precision@k** = relevant results in the top k / k.
- **Recall@k** = relevant results in the top k / total relevant. **The key metric for RAG**: did the right
  passage make it into the k we send to the LLM?
- **Hit rate@k**: 1 if at least one relevant result is in the top k. Common when each query has one gold passage.
- **MRR** (mean reciprocal rank): the average of $1/\text{rank}$ of the first relevant result. It rewards putting it at the top.
- **nDCG@k**: handles graded relevance (2 = perfect passage, 1 = partially relevant) and discounts lower ranks:

$$
\text{DCG@k}=\sum_{i=1}^{k}\frac{rel_i}{\log_2(i+1)}
\qquad
\text{nDCG@k}=\frac{\text{DCG@k}}{\text{IDCG@k}}
$$

IDCG is the DCG of the ideal ordering, so nDCG falls in $[0,1]$.

**Worked example.** Two relevant passages (relevance 1 each), retrieved at ranks 1 and 3:
DCG = $1/\log_2 2 + 1/\log_2 4 = 1 + 0.5 = 1.5$. Ideal = ranks 1 and 2: $1 + 1/\log_2 3 \approx 1.631$.
nDCG ≈ **0.92**. MRR for this query = 1/1 = **1.0**. Recall@2 = **0.5**, Recall@3 = **1.0**.

## 3. Which metric when?

| Question | Metric |
|---|---|
| Does the LLM get what it needs? | **Recall@k** at your actual k |
| Is the best passage near the top (matters for lost-in-the-middle and reranking)? | **MRR**, **nDCG** |
| Does a reranker help? | nDCG@5 before vs. after, at the same candidate pool |

## 4. Is the difference real?

With 100 queries, recall@5 of 0.81 vs. 0.84 may be **noise**. Two simple tools:
- **Paired comparison:** compare the two systems *query by query* on the same queries.
- **Bootstrap confidence interval:** resample the queries with replacement 1,000 times, recompute the difference
  each time, and report the 2.5–97.5 percentile range. If it includes 0, you haven't shown an improvement.

## 5. Don't overfit the eval

If you tune chunk size, $k_1$, field weights and prompts against the same 100 questions, you'll fit those
100 questions. Split the gold set: **dev** (tune on it freely) and **test** (look at it rarely, report it).
Add new questions over time.

## 6. Error analysis matters more than the number

For every miss, ask *why*: vocabulary mismatch? a bad chunk boundary? the passage never ingested? a wrong locator?
Tag the failure types. The most frequent tag tells you what to build next. That's **eval-driven development**.

## In AristotleX

Phase 1: about 100 questions with gold passages, reporting recall@k, MRR and nDCG for BM25 vs. dense (and later hybrid, reranked).
Every retrieval change in Phases 2–3 must move these numbers on the dev split and be confirmed on test.

## Trade-offs

- **Hand-made vs. synthetic gold sets:** quality and realism vs. scale. Mix them, and keep a hand-made core.
- **Binary vs. graded relevance:** graded relevance is more informative (nDCG) but slower to label and less consistent between labelers.

## Beyond our scope

- **Pooling** (TREC style): when you can't judge every document, judge only the union of the systems' top results.
- **Online evaluation**: click-through, interleaving and A/B tests on real traffic (Lesson 29).
- **Inter-annotator agreement** (Cohen's κ), covered for judges in Lesson 10.

## Read

1. Manning et al., *Introduction to Information Retrieval*, ch. 8 (evaluation).
2. Järvelin & Kekäläinen, 2002, *Cumulated Gain-Based Evaluation of IR Techniques* (ACM TOIS): the origin of nDCG.
3. Thakur et al., 2021, *BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models*, arXiv:2104.08663.
4. Hamel Husain, *Your AI Product Needs Evals* (hamel.dev): error analysis first.

## Assessment

**Concepts**
1. Why is recall@k the main RAG metric, while MRR matters more once you add a reranker?
2. Compute recall@5, MRR and nDCG@5 for: relevant = {A, B}; returned = [C, A, D, E, B].
3. Explain how synthetic questions can inflate BM25's scores, and two ways to counter it.
4. Hybrid beats BM25 by 0.02 recall@5 on 100 queries. What do you do before celebrating?

**Code**: Write `learning/exercises/ex08_metrics.py` with `recall_at_k`, `mrr`, `ndcg_at_k` (graded) and
`bootstrap_diff(scores_a, scores_b, n=1000, seed=0) -> (low, high)`. Test against the worked example above and Q2.

**Design**: Design the composition of a 150-question gold set for AristotleX: how many of each type, how you'll source them,
and how you'll keep test questions from leaking into tuning.
