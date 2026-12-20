# Lesson 12: Deduplication: exact, near-duplicate, MinHash and LSH

> Modules: M8 · Roadmap: Phase 2 (near-duplicate removal) · Owner: Thread 2 (Knowledge)

The Jowett *Republic* is on Gutenberg, Wikisource and a dozen mirrors, each with slightly different line breaks and
headers. Without dedup, the top-5 results for a Plato question can be the same passage five times.

---

## 1. Why dedup matters

- **Retrieval:** duplicates crowd out diverse evidence in the top-k.
- **Index size and cost:** you pay to embed and store copies.
- **Evals:** a gold passage's duplicate counts as a "miss" unless you merge them.
- **Training (later):** duplicated training data increases memorization and hurts quality (Lee et al.).

## 2. Exact duplicates

Normalize (lowercase, collapse whitespace, strip punctuation), then hash (e.g. SHA-1) and keep one copy per hash.
Cheap and exact, but a single changed character defeats it.

## 3. Near-duplicates: Jaccard similarity on shingles

Represent each document as a set of **shingles** (overlapping word n-grams, e.g. 5-grams). Similarity:

$$
J(A,B)=\frac{|A\cap B|}{|A\cup B|}
$$

Two printings of the same translation score ~0.9 or higher. Different translations of the same passage score low (different wording),
and that's correct: **different translations are not duplicates**. They're valuable alternatives, and their relationship should be
recorded as metadata ("same Bekker span"), not deleted.

The problem: comparing all pairs is $O(N^2)$. At 1M documents that's about $5\times10^{11}$ comparisons.

## 4. MinHash: estimate Jaccard quickly

Apply a random hash function $h$ to every shingle and keep the **minimum**. The key property:

$$
P\big[\min h(A) = \min h(B)\big] = J(A,B)
$$

(The minimum over $A\cup B$ is equally likely to be any element. It lands in both sets exactly when that element is in $A\cap B$.)
Use $n$ independent hash functions (e.g. 128) to get a **signature** of $n$ numbers. The fraction of positions where two signatures agree
estimates $J$. Each document is now 128 integers instead of thousands of shingles.

## 5. LSH: avoid comparing all pairs

**Locality-Sensitive Hashing by banding:** split each signature into $b$ bands of $r$ rows ($n = b\cdot r$). Hash each band. Documents
sharing **any** identical band become *candidate pairs*, and only those get compared. The probability that a pair with similarity $s$ becomes a candidate:

$$
P(\text{candidate}) = 1-(1-s^r)^b
$$

This is an S-curve with its threshold near $(1/b)^{1/r}$. Tune $b, r$ so pairs above your target similarity (say 0.8) almost always collide and pairs
below 0.5 rarely do. Example: $n=128$, $b=16$, $r=8$ gives a threshold of $(1/16)^{1/8} \approx 0.71$.

## 6. SimHash (an alternative)

Charikar's SimHash makes one 64-bit fingerprint per document, where similar documents have fingerprints with a small **Hamming distance**.
It's very compact, and was used for web-scale near-dup detection of pages. MinHash approximates Jaccard. SimHash approximates cosine similarity of feature vectors.

## 7. Where in the pipeline?

1. **Document level** after cleaning: drop mirror copies of whole works.
2. **Chunk level** after chunking: catch repeated prefaces, quoted passages, boilerplate.
3. **Result level** at query time: collapse near-identical passages in the top-k (cheap and always worth it).

Keep a **cluster id** for each duplicate group rather than deleting blindly, so the decision can be audited and undone.

## In AristotleX

Phase 2: MinHash/LSH near-dup removal so the same translation from different sources counts once, while different translations
are linked by locator as alternatives.

## Trade-offs

- **Shingle size:** small shingles (2–3) make unrelated texts look similar. Large ones (8+) miss near-dups with small edits. 5 words is a common default.
- **Threshold:** too low and you merge distinct texts (commentary quoting the original!). Too high and copies slip through. Check sample pairs by hand at the threshold.

## Beyond our scope

- **Suffix-array exact substring dedup** (used to remove repeated spans in LLM training corpora).
- **Semantic dedup** with embeddings (cluster by meaning, e.g. for paraphrases).

## Read

1. Broder, 1997, *On the Resemblance and Containment of Documents*: the original MinHash.
2. Leskovec, Rajaraman & Ullman, *Mining of Massive Datasets* (free online), ch. 3: the clearest MinHash/LSH explanation.
3. Lee et al., 2021, *Deduplicating Training Data Makes Language Models Better*, arXiv:2107.06499.
4. Charikar, 2002, *Similarity Estimation Techniques from Rounding Algorithms* (SimHash), STOC.

## Assessment

**Concepts**
1. Prove (informally) why $P[\min h(A)=\min h(B)] = J(A,B)$.
2. Why shouldn't two different translations of the same passage be deduplicated? What should happen instead?
3. With $b=20$, $r=5$, what's the approximate threshold? What's $P(\text{candidate})$ for $s = 0.5$ and for $s = 0.9$?
4. A commentary quotes a full page of Aristotle. At what level would your dedup catch it, and should it?

**Code**: Write `learning/exercises/ex12_minhash.py` with `shingles(text, n)`, `minhash(shingle_set, num_perm, seed)` and
`lsh_candidates(signatures, b, r)`. Test: two copies of a text differing in a few words become candidates. Two unrelated texts don't.
The MinHash estimate is within 0.1 of the true Jaccard for 256 permutations.

**Design**: You have 2 million chunks. Estimate the memory for 128-value MinHash signatures (32-bit ints), and describe how you'd process them in batches.
