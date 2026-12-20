# AristotleX: the AI engineering course

32 lessons that take you from "what is a token" to training, aligning and serving your own philosophy model, all taught through building AristotleX.
Each lesson has: the concept from first principles → how it shows up in AristotleX → trade-offs → beyond our scope → further reading → an assessment
(concept questions, a coding exercise, a design question).

- **Read:** the PDFs in [`pdf/`](pdf/) (formulas rendered), or the `.md` files in [`lessons/`](lessons/).
- **Exercises:** write them in [`exercises/`](exercises/). Lesson 00's exercise already has its tests. For later exercises, the Teacher adds tests when you start the lesson.
- **Grading:** say "grade NN" in the Teacher thread. Progress is tracked in [`STATE.md`](STATE.md).
- **Rebuild a PDF:** `python3 learning/topdf.py learning/lessons/NN-name.md` (needs Chrome and an internet connection).
- **Syllabus:** [`CURRICULUM.md`](CURRICULUM.md) (24 modules M1–M24).

Lessons were written ahead of the build. When Threads 2 and 3 ship each piece, a "sync" adds "In our code" references to the real files.

| # | Lesson | Modules | Phase | PDF |
|---|---|---|---|---|
| 00 | [Foundations: how an AI philosopher knows things](lessons/00-foundations.md) · [assessment](assessments/00-foundations.md) | M2–M6, M10 | all | [lesson](pdf/lesson-00-foundations.pdf) · [assessment](pdf/assessment-00-foundations.pdf) |
| 01 | [Engineering setup for AI projects](lessons/01-engineering-setup.md) | M1 | 0 | [pdf](pdf/lesson-01-engineering-setup.pdf) |
| 02 | [Inside the LLM](lessons/02-inside-the-llm.md) | M2 | all | [pdf](pdf/lesson-02-inside-the-llm.pdf) |
| 03 | [Prompt engineering and the Aristotle persona](lessons/03-prompting-and-persona.md) | M3 | 0 | [pdf](pdf/lesson-03-prompting-and-persona.pdf) |
| 04 | [Calling LLM APIs like an engineer](lessons/04-calling-llm-apis.md) | M3, M21 | 0 | [pdf](pdf/lesson-04-calling-llm-apis.pdf) |
| 05 | [Text processing and chunking](lessons/05-text-processing-and-chunking.md) | M6, M7 | 0–1 | [pdf](pdf/lesson-05-text-processing-and-chunking.pdf) |
| 06 | [Lexical search: inverted index, BM25, BM25F, mixed corpora](lessons/06-lexical-search.md) | M5 | 0, 3 | [pdf](pdf/lesson-06-lexical-search.pdf) |
| 07 | [Embeddings](lessons/07-embeddings.md) | M4 | 1 | [pdf](pdf/lesson-07-embeddings.pdf) |
| 08 | [Retrieval evaluation and gold sets](lessons/08-retrieval-evaluation.md) | M10 | 1 | [pdf](pdf/lesson-08-retrieval-evaluation.pdf) |
| 09 | [Grounded generation and citations](lessons/09-grounded-generation.md) | M6 | 0–1 | [pdf](pdf/lesson-09-grounded-generation.pdf) |
| 10 | [Evaluating generation and LLM-as-judge](lessons/10-generation-evaluation.md) | M10 | 1, 5 | [pdf](pdf/lesson-10-generation-evaluation.pdf) |
| 11 | [Data engineering and licensing](lessons/11-data-engineering-and-licensing.md) | M7 | 2 | [pdf](pdf/lesson-11-data-engineering-and-licensing.pdf) |
| 12 | [Deduplication: MinHash and LSH](lessons/12-deduplication.md) | M8 | 2 | [pdf](pdf/lesson-12-deduplication.pdf) |
| 13 | [Vector search at scale: HNSW, IVF, PQ](lessons/13-vector-search-at-scale.md) | M9 | 2 | [pdf](pdf/lesson-13-vector-search-at-scale.pdf) |
| 14 | [Hybrid search and rank fusion (RRF)](lessons/14-hybrid-search-and-fusion.md) | M11 | 3 | [pdf](pdf/lesson-14-hybrid-search-and-fusion.pdf) |
| 15 | [Reranking and late interaction](lessons/15-reranking.md) | M11 | 3 | [pdf](pdf/lesson-15-reranking.pdf) |
| 16 | [Query understanding: rewriting, HyDE, routing](lessons/16-query-understanding.md) | M11 | 3 | [pdf](pdf/lesson-16-query-understanding.pdf) |
| 17 | [Advanced RAG architectures, and long context vs. RAG](lessons/17-advanced-rag-architectures.md) | M12 | 1, 3–4 | [pdf](pdf/lesson-17-advanced-rag-architectures.pdf) |
| 18 | [Tool use and agents](lessons/18-tool-use-and-agents.md) | M13 | 4 | [pdf](pdf/lesson-18-tool-use-and-agents.pdf) |
| 19 | [Aristotle's logic as code: neuro-symbolic reasoning](lessons/19-aristotles-logic-as-code.md) | M17, M13 | 4 | [pdf](pdf/lesson-19-aristotles-logic-as-code.pdf) |
| 20 | [The Model Context Protocol (MCP)](lessons/20-mcp.md) | M14 | 4 | [pdf](pdf/lesson-20-mcp.pdf) |
| 21 | [Memory and conversation state](lessons/21-memory-and-state.md) | M15 | 4 | [pdf](pdf/lesson-21-memory-and-state.pdf) |
| 22 | [LLM security and red-teaming](lessons/22-llm-security-and-red-teaming.md) | M16 | 5 | [pdf](pdf/lesson-22-llm-security-and-red-teaming.pdf) |
| 23 | [Debate, sycophancy and real unbreakability](lessons/23-debate-sycophancy-unbreakability.md) | M17 | 5 | [pdf](pdf/lesson-23-debate-sycophancy-unbreakability.pdf) |
| 24 | [Classic ML foundations](lessons/24-classic-ml-foundations.md) | M24 | 6 | [pdf](pdf/lesson-24-classic-ml-foundations.pdf) |
| 25 | [Fine-tuning: SFT, LoRA, QLoRA, synthetic data](lessons/25-fine-tuning.md) | M18 | 6 | [pdf](pdf/lesson-25-fine-tuning.pdf) |
| 26 | [Alignment: RLHF, DPO, Constitutional AI, RLVR](lessons/26-alignment-rlhf-dpo-rl.md) | M19 | 6 | [pdf](pdf/lesson-26-alignment-rlhf-dpo-rl.pdf) |
| 27 | [The routes to AristotleX, and training a philosophy LLM](lessons/27-routes-and-training-a-philosophy-llm.md) | M18–M20, M7 | all, 6 | [pdf](pdf/lesson-27-routes-and-training-a-philosophy-llm.pdf) |
| 28 | [Inference and serving](lessons/28-inference-and-serving.md) | M20 | 6 | [pdf](pdf/lesson-28-inference-and-serving.pdf) |
| 29 | [LLMOps: observability, caching, cost, CI evals](lessons/29-llmops.md) | M21 | 1, 7 | [pdf](pdf/lesson-29-llmops.pdf) |
| 30 | [Shipping: APIs, streaming, deployment, product](lessons/30-shipping.md) | M22 | 7 | [pdf](pdf/lesson-30-shipping.pdf) |
| 31 | [Multimodal: vision, OCR, document images, speech](lessons/31-multimodal.md) | M23 | beyond | [pdf](pdf/lesson-31-multimodal.pdf) |

**Suggested order:** 00 → 01–04 (foundations) → 05–10 (the RAG core, alongside Phases 0–1) → 27 (the big picture) → 11–17 → 18–23 → 24–26, 28 → 29–31.

Citations are written from memory, and every reference is to a real, well-known work as far as the Teacher knows. Still, check the arXiv ids and details before quoting them.
