# Lesson 13: Vector search at scale: ANN, HNSW, IVF, PQ, vector databases

> Modules: M9 · Roadmap: Phase 2 (scale the index to millions of chunks) · Owner: Thread 2 (Knowledge)

Your numpy top-k (Lesson 07) compares the query with every vector: exact, simple, and $O(N\cdot d)$. At 10M × 1024
dims that's about 10 billion multiply-adds per query, plus 40 GB of float32 vectors. This lesson covers how real systems avoid that.

---

## 1. Exact vs. approximate

**Approximate nearest neighbor (ANN)** search gives up a little recall for orders of magnitude in speed. Measure it as
**ANN recall@k**: the fraction of the true top-k (from brute force) that the index returns. Typical targets are 0.95–0.99.

Rule of thumb: **under ~1M vectors, brute force on a modern machine is often fine** (milliseconds with BLAS or a GPU).
Reach for ANN when latency, memory or QPS force it.

## 2. HNSW: graph search

**Hierarchical Navigable Small World** graphs:
- Each vector is a node linked to about $M$ near neighbors.
- Several layers: every node is in layer 0, and exponentially fewer are in the higher layers (like a skip list).
- **Search:** start at the top layer, move greedily toward the query, drop a layer, repeat. At layer 0, keep a candidate list of size `efSearch`.

| Parameter | Effect |
|---|---|
| `M` | more links: better recall, more memory |
| `efConstruction` | a bigger candidate list while building: a better graph, slower build |
| `efSearch` | a bigger list while searching: **higher recall, higher latency**. Tunable per query |

HNSW gives excellent recall and latency, but **holds everything in RAM** (vectors + graph), and deletes and updates are awkward.

## 3. IVF: cluster and probe

**Inverted File index:** run k-means to get `nlist` centroids and assign each vector to its nearest centroid. At query time, find the
`nprobe` nearest centroids and search only their lists. Raising `nprobe` trades latency for recall. It trains quickly and scales well,
but recall suffers for vectors near cluster boundaries.

## 4. Product Quantization: compress the vectors

**PQ** splits each $d$-dim vector into $m$ subvectors, runs k-means with 256 centroids on each subspace, and stores each subvector as a
1-byte centroid id. A 768-dim float32 vector (3,072 bytes) with $m=96$ becomes **96 bytes, 32× smaller**. Distances are computed
from lookup tables (asymmetric distance computation). The cost is some accuracy, usually recovered by **re-ranking the top candidates with full vectors**.

**IVF-PQ** combines the two: cluster, then store PQ codes per list. That's how billion-scale search fits on one machine (FAISS).

## 5. Simpler compression

| Method | Size reduction | Notes |
|---|---|---|
| float16 | 2× | almost free in quality |
| **scalar int8** | 4× | small loss. Widely supported |
| **binary** (1 bit/dim) | 32× | large loss on its own. Strong with full-precision **rescoring** of the top candidates |
| Matryoshka truncation | dims/k | needs a model trained for it (Lesson 07) |

## 6. Filtering, where ANN gets hard

"Search only Aristotle's own works" combines similarity with a metadata filter:
- **Post-filter:** ANN returns the top 100, then you drop non-matches. If the filter is selective (1% of the corpus), you may get almost nothing back.
- **Pre-filter:** restrict candidates first. Exact, but can break the graph traversal assumptions in HNSW.
- Good vector databases implement **filtered search** natively. Test it with your real filters.

## 7. Vector databases: the landscape

| Kind | Examples | When |
|---|---|---|
| Library | FAISS, hnswlib, usearch | you manage storage yourself. Maximum control |
| Embedded DB | LanceDB, Chroma, sqlite-vec | in-process, files on disk. Great for one machine |
| Postgres extension | pgvector | you already have Postgres. Vectors next to relational data |
| Dedicated server | Qdrant, Milvus, Weaviate | large scale, filtering, replication, multi-tenant |
| Search engine + vectors | Elasticsearch/OpenSearch, Vespa | BM25 + vectors + filters in one system, which suits hybrid search |

For AristotleX: **start with brute force** (thousands of chunks today), then pick the smallest tool that handles millions with filters and hybrid search.
Decide **with a benchmark**, not from blog posts.

## 8. How to benchmark

Measure on *your* data and queries: **recall@k vs. brute force**, **p50/p95 latency**, **QPS**, **RAM**, **build time**, **filtered-query
recall**. Plot recall against latency for several parameter settings and choose the point that fits your latency budget.

## In AristotleX

Phase 2: "batched GPU/MPS embedding, an ANN index (HNSW / IVF-PQ), and a choice of vector DB with a benchmark (latency, recall, RAM)".
The sprint uses brute force or HNSW at thousands of chunks.

## Trade-offs

- **HNSW vs. IVF-PQ:** HNSW for the best recall and latency when RAM allows. IVF-PQ when memory is the constraint.
- **Managed vector DB vs. library:** convenience, scaling and filtering vs. cost, lock-in and another service to run.

## Beyond our scope

- **DiskANN / SPANN:** SSD-resident indexes for billion-scale search on modest RAM.
- **GPU indexes** (CAGRA in RAPIDS cuVS) for extreme throughput.
- **Sharding and replication** of vector indexes in distributed systems.

## Read

1. Malkov & Yashunin, 2016, *Efficient and Robust Approximate Nearest Neighbor Search Using Hierarchical Navigable Small World Graphs*, arXiv:1603.09320.
2. Jégou, Douze & Schmid, 2011, *Product Quantization for Nearest Neighbor Search* (IEEE TPAMI).
3. Johnson, Douze & Jégou, 2017, *Billion-scale Similarity Search with GPUs* (FAISS), arXiv:1702.08734.
4. Aumüller et al., 2018, *ANN-Benchmarks: A Benchmarking Tool for Approximate Nearest Neighbor Algorithms*, arXiv:1807.05614 (and ann-benchmarks.com).
5. The FAISS wiki: *Guidelines to choose an index*.

## Assessment

**Concepts**
1. Explain what `efSearch` trades, and why you'd change it per query rather than rebuilding the index.
2. A 768-dim vector with PQ $m=64$: how many bytes? What's the compression ratio from float32?
3. Why does post-filtering fail for selective filters? Give an AristotleX example.
4. When is brute force the *right* answer?

**Code**: Write `learning/exercises/ex13_ann.py`: build a simple IVF index (k-means with numpy, `nlist` lists) over 20,000 random normalized vectors,
search with `nprobe`, and measure recall@10 against brute force for nprobe ∈ {1, 4, 16}. Test that recall is non-decreasing in nprobe and that nprobe = nlist gives recall 1.0.

**Design**: Plan AristotleX's index for 5M chunks at 1024 dims with filters on author/work/type and a p95 latency budget of 100 ms on one 32 GB machine. Choose an index and compression, and justify each with numbers.
