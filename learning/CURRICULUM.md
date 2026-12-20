# AI Engineer curriculum

The Teacher thread follows this outline. Modules marked ★ are used directly in AristotleX.
The rest are skills an AI engineer needs anyway, so they get taught alongside the build.
Readings are starting points. The Teacher adds more in each lesson.

| # | Module | Core ideas | Read |
|---|---|---|---|
| M1 ★ | Python for AI eng | uv, typing, dataclasses, pytest, profiling, async | *Fluent Python* (Ramalho), 2nd ed. |
| M2 ★ | How LLMs work | tokens/BPE, attention, transformer block, sampling (temp, top-p), context windows | Vaswani et al. 2017 *Attention Is All You Need* (arXiv:1706.03762); Sennrich et al. *BPE* (arXiv:1508.07909); Jay Alammar, *The Illustrated Transformer*; Karpathy, *Let's build GPT* (video). Your own `tinyagent/` makes a good lab for this |
| M3 ★ | Prompt engineering | system prompts, few-shot, CoT, structured output, personas | Wei et al. *Chain-of-Thought* (arXiv:2201.11903); Anthropic prompt engineering docs |
| M4 ★ | Embeddings | contrastive learning, bi-encoders, cosine, Matryoshka, benchmarks | Reimers & Gurevych *Sentence-BERT* (arXiv:1908.10084); Karpukhin et al. *DPR* (arXiv:2004.04906); Kusupati et al. *Matryoshka* (arXiv:2205.13147); Muennighoff et al. *MTEB* (arXiv:2210.07316) |
| M5 ★ | Lexical search | inverted index, TF-IDF, BM25, tokenization for search | Robertson & Zaragoza 2009, *The Probabilistic Relevance Framework: BM25 and Beyond*; Manning et al., *Intro to Information Retrieval* ch. 1–6 (free online) |
| M6 ★ | RAG fundamentals | retrieve→augment→generate, chunking, grounding, citations, lost-in-the-middle | Lewis et al. *RAG* (arXiv:2005.11401); Liu et al. *Lost in the Middle* (arXiv:2307.03172); Anthropic, *Introducing Contextual Retrieval* (2024) |
| M7 ★ | Data engineering for LLMs | scraping ethics, licensing, parsing, normalization, Parquet, idempotent pipelines | Penedo et al. *The RefinedWeb Dataset* (arXiv:2306.01116); HF *FineWeb* blog |
| M8 ★ | Dedup | exact hashing, MinHash, LSH, near-dup | Broder 1997, *On the resemblance and containment of documents*; Lee et al. *Deduplicating Training Data Makes LMs Better* (arXiv:2107.06499) |
| M9 ★ | Vector search at scale | brute force → IVF, PQ, HNSW; recall/latency/RAM trade-offs; vector DBs | Malkov & Yashunin *HNSW* (arXiv:1603.09320); Jégou et al. 2011 *Product Quantization*; Johnson et al. *FAISS* (arXiv:1702.08734) |
| M10 ★ | Evaluation | IR metrics (recall@k, MRR, nDCG), gold sets, LLM-as-judge, judge calibration, eval-driven dev | Es et al. *RAGAS* (arXiv:2309.15217); Zheng et al. *LLM-as-a-Judge* (arXiv:2306.05685); Hamel Husain, *Your AI Product Needs Evals* |
| M11 ★ | Advanced retrieval | hybrid + RRF, rerankers, late interaction, query rewriting, HyDE | Cormack et al. 2009 *Reciprocal Rank Fusion*; Nogueira & Cho (arXiv:1901.04085); Khattab & Zaharia *ColBERT* (arXiv:2004.12832); Gao et al. *HyDE* (arXiv:2212.10496) |
| M12 | RAG variants | GraphRAG, Self-RAG, CRAG, agentic RAG, long-context vs. RAG | Edge et al. *GraphRAG* (arXiv:2404.16130); Asai et al. *Self-RAG* (arXiv:2310.11511) |
| M13 ★ | Tool use & agents | function calling, ReAct, agent loops, when *not* to use agents | Yao et al. *ReAct* (arXiv:2210.03629); Schick et al. *Toolformer* (arXiv:2302.04761); Anthropic, *Building Effective Agents* (2024) |
| M14 ★ | MCP & integrations | Model Context Protocol servers/clients, tool schemas | modelcontextprotocol.io spec |
| M15 ★ | Memory & state | conversation memory, summarization, long-term stores | Packer et al. *MemGPT* (arXiv:2310.08560) |
| M16 ★ | LLM security | prompt injection (direct/indirect), jailbreaks, data exfiltration, guardrails | Greshake et al. *Indirect Prompt Injection* (arXiv:2302.12173); OWASP Top 10 for LLM Applications; Simon Willison's prompt-injection posts |
| M17 ★ | Reasoning & debate | argumentation theory, multi-agent debate, self-consistency | Dung 1995, *On the acceptability of arguments*; Du et al. *Multiagent Debate* (arXiv:2305.14325); Wang et al. *Self-Consistency* (arXiv:2203.11171) |
| M18 | Fine-tuning | SFT, LoRA, QLoRA, data curation, catastrophic forgetting | Hu et al. *LoRA* (arXiv:2106.09685); Dettmers et al. *QLoRA* (arXiv:2305.14314) |
| M19 | Alignment | RLHF, reward models, DPO, Constitutional AI | Ouyang et al. *InstructGPT* (arXiv:2203.02155); Rafailov et al. *DPO* (arXiv:2305.18290); Bai et al. *Constitutional AI* (arXiv:2212.08073) |
| M20 | Inference & serving | KV cache, batching, PagedAttention, quantization (int8/4, GGUF), speculative decoding | Kwon et al. *vLLM* (arXiv:2309.06180); Leviathan et al. *Speculative Decoding* (arXiv:2211.17192); Dettmers et al. *LLM.int8()* (arXiv:2208.07339) |
| M21 ★ | LLMOps | tracing, observability, caching, cost/latency budgets, CI for evals, A/B tests | Chip Huyen, *AI Engineering* (O'Reilly, 2025); Eugene Yan, *Patterns for Building LLM-based Systems & Products* |
| M22 ★ | Product & deployment | streaming UX, APIs, containers, rate limits, privacy | Chip Huyen, *Designing Machine Learning Systems* |
| M23 | Multimodal | vision-language models, OCR for scanned manuscripts, speech | Radford et al. *CLIP* (arXiv:2103.00020) |
| M24 | Classic ML you're still expected to know | train/val/test, overfitting, metrics, gradient descent, backprop | Karpathy, *micrograd* / *Neural Networks: Zero to Hero* |
