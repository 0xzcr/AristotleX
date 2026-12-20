# Lesson 28: Inference and serving

> Modules: M20 · Roadmap: Phase 6 (serve the fine-tuned model locally; compare cost and latency)

Once you have your own model (route E), you have to run it. Serving is where model architecture meets hardware.

---

## 1. Two phases with different bottlenecks

- **Prefill:** process the whole prompt in parallel. **Compute-bound** (lots of matrix multiplies). Sets **time to first token (TTFT)**.
- **Decode:** generate one token at a time, each needing **all the weights read from memory**. **Memory-bandwidth-bound**. Sets the **time per output token (TPOT)**.

A useful upper bound for single-stream decode speed:

$$
\text{tokens/s} \lesssim \frac{\text{memory bandwidth}}{\text{bytes of weights read per token}}
$$

Example: a 4-bit 8B model is about 4.5 GB. On a laptop with ~200 GB/s bandwidth the ceiling is ~44 tokens/s. On a datacenter GPU at ~3 TB/s it's ~650 tokens/s.
That's why **quantization speeds up decode**: fewer bytes per token.

## 2. Metrics

| Metric | Meaning |
|---|---|
| TTFT | time until the first token appears (perceived responsiveness) |
| TPOT / inter-token latency | streaming speed |
| Throughput | total tokens/s across all users (cost efficiency) |
| p50 / p95 / p99 | latency distribution. Tails matter more than averages |

Latency and throughput trade against each other: bigger batches raise throughput and slow each request.

## 3. Batching

- **Static batching:** wait for a batch, run until all requests finish. Short requests wait on long ones.
- **Continuous batching:** add and remove requests from the running batch at every step. The default in modern servers, giving much higher throughput.

## 4. KV cache memory and PagedAttention

The KV cache (Lesson 02) can exceed the weights' size with many concurrent long requests. Allocating one contiguous block per request wastes memory to fragmentation.
**PagedAttention** (vLLM) stores the KV cache in fixed-size pages, like OS virtual memory: near-zero waste, sharing of common prefixes, and far more concurrent requests.

## 5. Quantization

| Precision | Bytes/param | 8B model | Notes |
|---|---|---|---|
| fp16/bf16 | 2 | 16 GB | baseline |
| int8 | 1 | 8 GB | LLM.int8() handles outlier features specially |
| 4-bit (GPTQ, AWQ, GGUF Q4) | ~0.5–0.6 | ~4.5–5 GB | small quality loss. The local-inference default |
| 2–3 bit | <0.4 | ~3 GB | noticeable degradation |

**GPTQ** quantizes layer by layer using second-order information to minimize error. **AWQ** protects the weights that matter most for activations. **GGUF** is llama.cpp's
file format with many "k-quant" variants. Always **re-run your evals** on the quantized model, because quality loss is task-dependent.

## 6. Speculative decoding

A small **draft model** proposes k tokens. The big model **verifies them all in one parallel pass** and accepts the longest correct prefix. Because verification uses rejection sampling,
**the output distribution is exactly the big model's**, just faster (often 2–3×). Variants use extra prediction heads instead of a separate draft model.

## 7. Attention kernels

**FlashAttention** computes exact attention while avoiding writing the huge $n\times n$ matrix to slow GPU memory, tiling the computation through fast on-chip memory.
It made long contexts practical and is now standard in training and serving.

## 8. Serving stacks

| Tool | Where | Notes |
|---|---|---|
| **vLLM** | GPU servers | PagedAttention, continuous batching, OpenAI-compatible API |
| **SGLang** | GPU servers | fast, with strong prefix caching |
| **TGI** (Hugging Face) | GPU servers | production-oriented |
| **llama.cpp** | CPU / Mac / small GPUs | GGUF quantization, runs anywhere |
| **Ollama** | desktop | friendly wrapper around llama.cpp |
| **MLX / MLX-LM** | Apple Silicon | Apple's framework. Inference and LoRA training on your Mac |

## 9. API vs. self-hosted: the economics

Self-hosting wins when utilization is **high and steady** (the GPU is busy), when data must stay private or offline, or when you need a custom model.
APIs win for spiky or low traffic, frontier quality, and zero operations. Compute your break-even point: GPU cost per hour ÷ tokens per hour served vs. the API price per token.

## In AristotleX

Phase 6: serve the fine-tuned model locally (llama.cpp or MLX on the Mac, vLLM on a GPU box) and compare its cost, latency and eval scores with the Claude baseline.

## Trade-offs

- **Quantization:** speed and memory vs. quality. Measure it on your evals, never assume.
- **Bigger batches:** throughput vs. per-user latency.

## Beyond our scope

- **Tensor/pipeline parallelism** for models that don't fit on one GPU.
- **Disaggregated serving** (separate prefill and decode machines).
- **Custom kernels** (Triton, CUDA).

## Read

1. Kwon et al., 2023, *Efficient Memory Management for Large Language Model Serving with PagedAttention* (vLLM), arXiv:2309.06180.
2. Leviathan, Kalman & Matias, 2022, *Fast Inference from Transformers via Speculative Decoding*, arXiv:2211.17192.
3. Dao et al., 2022, *FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness*, arXiv:2205.14135.
4. Dettmers et al., 2022, *LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale*, arXiv:2208.07339.
5. Frantar et al., 2022, *GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers*, arXiv:2210.17323.
6. Lin et al., 2023, *AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration*, arXiv:2306.00978.

## Assessment

**Concepts**
1. Why is decode memory-bandwidth-bound while prefill is compute-bound?
2. Estimate the maximum decode speed of a 4-bit 8B model on a machine with 400 GB/s memory bandwidth.
3. How can speculative decoding be faster *and* produce exactly the big model's distribution?
4. When does self-hosting beat an API on cost? Name the key variable.

**Code**: Write `learning/exercises/ex28_serving.py` with `kv_cache_bytes(layers, kv_heads, head_dim, tokens, bytes_per)`, `weights_bytes(params, bits)` and
`max_decode_tps(bandwidth_gbs, model_bytes)`. Then a function returning the max concurrent 8k-token conversations that fit in a given GPU memory alongside the weights. Tests with hand-computed values.

**Design**: Plan serving for a fine-tuned 8B AristotleX for 50 concurrent users with p95 TTFT under 1 s. Hardware, quantization, server, batching, and how you'd load-test it.
