# Lesson 06: Lexical search in depth: inverted indexes, BM25, BM25F, mixed corpora

> Modules: M5 · Roadmap: Phase 0 (BM25 from scratch), Phase 3 (BM25F) · Owner: Thread 2 (Knowledge)
> Builds on Lesson 00 §5 and your BM25 exercise.

---

## 1. The inverted index

Scoring every document for every query is $O(N)$, which is too slow at millions of chunks. An **inverted index**
maps each term to the documents containing it:

```
virtue    → [(d12, tf=3), (d40, tf=1), (d77, tf=2), ...]   # a posting list
eudaimonia→ [(d40, tf=2), (d91, tf=1)]
```

At query time you only touch the posting lists of the query terms. That's why lexical search stays fast at
billions of documents (search engines, Lucene/Elasticsearch, Tantivy).

## 2. Analysis: what counts as a "term"?

The same pipeline must run on both documents and queries:
1. **Tokenize** (split on whitespace and punctuation, or something smarter).
2. **Lowercase.**
3. **Stopwords**: drop "the", "of"… (with BM25 this matters less, since IDF already down-weights them).
4. **Stemming** (Porter: "virtues", "virtuous" → "virtu") or **lemmatization** (dictionary-based: "better" → "good").
5. **Domain normalization**: for us, **transliteration and accent folding**, so that `εὐδαιμονία`,
   `eudaimonia` and `eudaemonia` can all match.

If the analysis steps differ between indexing and querying, matches fail silently. That's a classic bug.

## 3. From TF-IDF to BM25

**TF-IDF**: score = term frequency × inverse document frequency. Simple, but TF grows without limit and
long documents win just by being long.

**BM25** fixes both (formula in Lesson 00):
- **Saturation** through $k_1$: the TF contribution approaches $(k_1+1)$ as tf grows, never higher.
- **Length normalization** through $b$: the term frequency is scaled by document length relative to the average.

Where it comes from: the **Probabilistic Relevance Framework** ranks documents by the probability that they are relevant.
The Robertson–Spärck Jones weight gives the IDF part. A "2-Poisson / eliteness" model (some documents are *about*
a term, others mention it in passing) motivates the saturating TF curve. BM25 is a practical approximation
of that theory, which is why it has stayed a strong baseline for 30 years.

**Tuning.** $k_1 \in [1.2, 2.0]$, $b \approx 0.75$ are the defaults. Tune both on your gold set. Short, uniform
chunks (like ours) often want a lower $b$.

## 4. BM25+ (long documents)

With strong length normalization, a long document that matches a term can score **below** a short document
that doesn't match it at all on other terms. BM25+ adds a small constant $\delta$ (≈1) to every non-zero term contribution:

$$
\text{score}=\sum_{q} \text{IDF}(q)\left[\frac{f(q,D)(k_1+1)}{f(q,D)+k_1\left(1-b+b\frac{|D|}{\text{avgdl}}\right)}+\delta\right]
$$

## 5. BM25F (multi-field documents)

Our chunks have fields: `work`, `heading`, `context` (Phase 3) and `body`. A term in the heading
"Book II: How moral virtue is acquired" says more than the same term deep in the body.

**The wrong way:** compute BM25 per field and add the scores. Each field then saturates separately, so a term in
both title and body gets two saturated contributions, which breaks the saturation logic.

**BM25F:** combine the weighted, length-normalized frequencies first, then saturate once:

$$
\tilde{tf}(q,D)=\sum_{f}\frac{w_f\cdot tf_f(q)}{1-b_f+b_f\frac{len_f}{avglen_f}}
\qquad
\text{BM25F}=\sum_{q}\text{IDF}(q)\cdot\frac{\tilde{tf}}{k_1+\tilde{tf}}
$$

Field weights $w_f$ and per-field $b_f$ are tuned on the gold set.

## 6. Mixed corpora: textbooks, articles, primary texts

**Specialize at ingestion, standardize at ranking.** Each source type gets its own parser and chunker, but they all
produce the same `Passage` schema, which goes into one index and one ranker. Ranking compares all
documents in one list, so scores have to mean the same thing everywhere.

Type-specific problems and their real fixes:

| Problem | Fix |
|---|---|
| very different lengths | chunk to similar sizes, then let $b$ handle the rest |
| archaic vs. modern vocabulary ("felicity" vs. "happiness") | lexical search *can't* fix this, which is why we add dense search |
| IDF skewed by the dominant type (80% commentary) | document type as metadata, plus filters |
| "his own words" vs. "scholars on him" | intent routing → filter by type |

**Scores from separate indexes aren't comparable** (different IDF statistics). If you ever split indexes,
merge by **rank** with Reciprocal Rank Fusion (Lesson 13), never by raw score.

## 7. Learned sparse retrieval (a preview)

**SPLADE** uses a transformer to produce a sparse vector over the vocabulary. It assigns weights to related terms that
don't appear in the text (expansion), so "felicity" can match "happiness" while still using an
inverted index. It sits between BM25 and dense retrieval.

## In AristotleX

- Phase 0: your from-scratch BM25 behind `retrieve()`.
- Phase 3: BM25F over `{work, heading, context, body}` with weights tuned on the gold set, document type as a metadata filter,
  and dense search fused with RRF.
- Production: a library (Tantivy, Lucene-based engines, or `bm25s`), keeping the scratch version as a reference and a test oracle.

## Trade-offs

- **Stemming:** improves recall ("virtues" ↔ "virtue") but can merge unrelated words ("university" / "universe" under
  aggressive stemmers). Measure it.
- **A library vs. your own implementation:** libraries are fast and battle-tested. Yours shows what's going on.
  Use yours to check the library's output on small cases.

## Beyond our scope

- **Index compression** (variable-byte, PForDelta) and **WAND/MaxScore** dynamic pruning, which make top-k
  retrieval fast on huge indexes.
- **Query languages** (phrase queries, proximity operators, Boolean search).

## Read

1. Manning, Raghavan & Schütze, *Introduction to Information Retrieval* (free online): ch. 1–2 (indexes), ch. 6 (scoring), ch. 11 (probabilistic IR).
2. Robertson & Zaragoza, 2009, *The Probabilistic Relevance Framework: BM25 and Beyond*, Foundations and Trends in IR.
3. Robertson, Zaragoza & Taylor, 2004, *Simple BM25 Extension to Multiple Weighted Fields* (CIKM).
4. Lv & Zhai, 2011, *Lower-Bounding Term Frequency Normalization* (CIKM): BM25+.
5. Formal et al., 2021, *SPLADE: Sparse Lexical and Expansion Model for First Stage Ranking*, arXiv:2107.05720.

## Assessment

**Concepts**
1. Why is summing per-field BM25 scores wrong? Construct a two-field example where it over-rewards a document.
2. A user searches `eudaimonia` but half the corpus writes `eudaemonia` and some writes `εὐδαιμονία`. Fix it at which stage?
3. When would you choose a low $b$? Relate it to how we chunk.
4. Explain why scores from two BM25 indexes over different subsets can't be compared directly.

**Code**: Extend your Lesson 00 solution into `learning/exercises/ex06_bm25f.py` with
`bm25f_scores(query, docs: list[dict[str, list[str]]], weights, b_per_field, k1)`. Tests: (a) with one field, weight 1 and $b_f=b$, it equals
your Lesson 00 BM25 divided by the constant $(k_1+1)$ (work out why from the two formulas); (b) a term in a heavily weighted field outranks the same term in the body;
(c) the term in both fields saturates **once**: the score must be below the sum of the two single-field scores.

**Design**: Sketch an inverted index for 5 million chunks. Roughly how much memory do the posting lists need if the average chunk has 300 tokens
and 150 unique terms? What changes if you also store term positions for phrase queries?
