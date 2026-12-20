# Lesson 04: Calling LLM APIs like an engineer

> Modules: M3, M21 · Roadmap: Phase 0 (LLM client) · Owner: Thread 3 (Mind)
> Written ahead of the build. API details change often. **Check the live docs before relying on any specific parameter.**

Getting text back from an API takes one line. A client that is fast, cheap, robust and observable takes some care.

---

## 1. The request

Every modern chat API has the same shape: a **system prompt**, a list of **messages** (user/assistant turns),
optional **tools**, and settings. With the Anthropic Python SDK:

```python
import anthropic
client = anthropic.Anthropic()          # reads ANTHROPIC_API_KEY (or a saved `ant auth login` profile)
resp = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=16000,
    system=ARISTOTLE_PROMPT,
    messages=[{"role": "user", "content": "Is a happy life just a pleasant one?"}],
)
print(resp.content[0].text, resp.usage)
```

Things to notice:
- The API is **stateless**: you resend the whole conversation every turn. Memory is *your* job (Lesson 21).
- `usage` tells you input, output and cached tokens. **Log it on every call.**
- Always check `stop_reason` before trusting the output: `end_turn` (finished), `max_tokens` (cut off),
  `tool_use` (wants a tool), `refusal`.

## 2. Thinking and effort

Current Claude models think adaptively, and **effort** (`low` … `max`) trades depth against tokens and latency.
For AristotleX: casual chat works at low or medium effort, while hard dialectic and eval judging deserve high. Treat effort as an
experiment variable and measure it. Don't guess.

Also, as Lesson 02 said, the newest models **reject `temperature`/`top_p`/`top_k`**. Steer through the prompt, effort and structured outputs instead.

## 3. Streaming

Without streaming, the user stares at nothing until the whole answer is generated. With streaming, tokens show up
as they're produced. The metric is **time to first token (TTFT)**. Stream every user-facing reply, and any
request with a long output (which also avoids HTTP timeouts).

## 4. Failures will happen

| Failure | Cause | Handling |
|---|---|---|
| 429 rate limit | too many requests or tokens per minute | retry with **exponential backoff + jitter**. The SDKs retry automatically (2 retries by default), so don't write a second retry loop around them |
| 5xx / overloaded | provider-side | retry with backoff, and maybe fall back to another model |
| Timeout | long generation without streaming | stream, or raise the timeout |
| `max_tokens` stop | output budget too small | raise it. Don't lowball `max_tokens` |
| Malformed JSON | model output | use schema-enforced structured outputs, and validate anyway |

Catch errors **specifically** (rate limit vs. connection vs. bad request). A blanket `except Exception` hides
whether to retry, fix your request, or give up.

## 5. Cost

$$
\text{cost per turn} = \frac{\text{input tokens} \cdot p_{in} + \text{output tokens} \cdot p_{out}}{10^6}
$$

Prices are per million tokens. Check the provider's pricing page; as of Nov 2026 the default Opus-tier model was about
4 USD in / 20 USD out per million. In RAG, **input usually dominates**: the system prompt + 8 passages + history can be
5–10k tokens for a 300-token answer.

The levers, in the order to try them:
1. **Prompt caching** (free win): mark the stable prefix (tools + system prompt) as cacheable. Cache hits are billed at a
   small fraction of the input price and also cut latency. The cache matches on an **exact prefix**: any byte change
   (a timestamp in the system prompt!) invalidates everything after it. Check `cache_read_input_tokens` in `usage` to confirm hits.
2. **Send fewer, better passages** (a retrieval improvement: Lessons 14–15).
3. **Batch API** for offline work (eval runs, synthetic data): asynchronous, at about half price.
4. **Lower effort, or a smaller model, for subtasks** (query rewriting, LLM-as-judge on easy items), but only after measuring that quality holds.

## 6. Counting tokens

Don't estimate with another vendor's tokenizer. Use the provider's **token-counting endpoint** to plan context budgets
("how many passages fit?").

## 7. Structured outputs and tools

The same endpoint handles tool use and schema-constrained output. Both come back as structured blocks you parse
as JSON, never by string-matching. Details in Lesson 18.

## 8. The client wrapper AristotleX needs

A thin module, nothing more:
- one place that builds the request (model, system prompt, tools, cache markers);
- logging of every call (prompt hash, passages ids, usage, latency, stop_reason);
- a fake client for unit tests.

Use the SDK's own types, errors and helpers. Don't wrap them in your own abstractions.

## In AristotleX

Thread 3's first item: "LLM client + CLI chat loop". When it lands, the Teacher will check: streaming on, cache markers placed
correctly, usage logged, errors caught specifically, no key in the code.

## Trade-offs

- **One frontier model for everything vs. a model cascade:** a cascade looks cheaper per call, but caches are per-model,
  and cheaper models may need more turns or retries. Judge by **cost per completed task**, not cost per request.
- **Stream vs. not:** streaming makes post-processing harder (you can't validate the whole answer before showing it).
  For high-stakes checks, validate after the stream ends and flag the answer if it fails.

## Beyond our scope

- **LLM gateways/routers** (one API in front of many providers, with failover, quotas and caching).
- **Self-hosted inference** with OpenAI-compatible servers (vLLM, llama.cpp): Lesson 28.

## Read

1. The Anthropic API docs: *Messages*, *Streaming*, *Prompt caching*, *Token counting*, *Batch processing* (platform.claude.com/docs).
2. AWS Architecture Blog, *Exponential Backoff and Jitter* (Marc Brooker): the classic explanation of retry storms.
3. Chip Huyen, *AI Engineering* (O'Reilly, 2025): the chapters on inference optimization and cost.

## Assessment

**Concepts**
1. Why does putting `datetime.now()` in the system prompt destroy your cache hit rate?
2. An answer comes back with `stop_reason = max_tokens`. What happened, what do you show the user, and what do you change?
3. Why is "cost per completed task" a better metric than "cost per request" when comparing models?
4. When does the Batch API make sense for AristotleX, and when doesn't it?

**Code**: Write `learning/exercises/ex04_cost.py` with `turn_cost(usage: dict, prices: dict) -> float` handling input, output,
cache-write and cache-read tokens separately. Test it against a hand-computed example.

**Design**: Estimate the monthly cost of AristotleX for 100 users × 20 turns/day, assuming 6k input tokens (4k of them cacheable) and
400 output tokens per turn. Compare with and without caching. Take prices from the live pricing page and show your working.
