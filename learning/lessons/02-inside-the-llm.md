# Lesson 02: Inside the LLM

> Modules: M2 · Roadmap: background for every phase · Lab: your own `../tinyagent/`
> Written ahead of the build.

You'll spend this whole project feeding text into a model and reading what comes out. This lesson
explains what happens in between, so that hallucinations, context limits, costs and
"lost in the middle" stop being mysteries.

---

## 1. Tokens

Models don't see characters or words. They see **tokens**: integer ids for frequent chunks of
text. **Byte-Pair Encoding (BPE)** builds the vocabulary like this:

1. Start with single bytes as the vocabulary.
2. Count every adjacent pair in a large corpus. Merge the most frequent pair into a new token.
3. Repeat until the vocabulary reaches the target size (e.g. 50k–200k).

The result: common words are one token, rare words split into pieces
(`eudaimonia` → `eud`, `aim`, `onia`, roughly), and Greek script costs many tokens per word.

Consequences you'll actually feel:
- **Cost and context limits are counted in tokens**, not words. In English, 1 token ≈ 0.75 words.
- **Ancient Greek and rare scripts are expensive**, at several times more tokens per word. This matters for Phase 2.
- **Models are bad at character-level tasks** (counting letters, exact Bekker strings) because they never
  see the characters.
- Always count tokens with the **provider's own tokenizer or token-counting endpoint**. Different
  models tokenize differently.

You built a BPE tokenizer in `tinyagent/` (`BPETokenizer`). Re-read it with this lesson open.

## 2. From tokens to vectors

Each token id looks up a row in an **embedding matrix**, giving a vector of size $d_{model}$. Position
information is added, which in modern models is usually **RoPE**: rotary embeddings that rotate the query and key vectors
by an angle that depends on position, so that attention scores depend on *relative* distance.

## 3. Attention: the core operation

Each position produces a **query** $q$, a **key** $k$ and a **value** $v$ (learned linear projections).
Each position looks at all earlier positions and takes a weighted average of their values:

$$
\text{Attention}(Q,K,V)=\text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V
$$

- $QK^\top$: how relevant every earlier token is to the current one (dot product).
- $\sqrt{d_k}$: keeps the scores from growing with dimension, which would make the softmax saturate.
- **Causal mask:** a token can't attend to future tokens. That's what makes it a *next*-token predictor.
- **Multi-head:** several attention operations run in parallel, each free to track different relations
  (syntax, coreference, "the premise this conclusion depends on").

**Cost:** comparing every token with every other is $O(n^2)$ in sequence length $n$. That's the
fundamental reason long context is expensive, and part of why RAG exists.

## 4. The transformer block

```
x ─► LayerNorm ─► Multi-head attention ─► + x ─► LayerNorm ─► MLP (expand 4x, nonlinearity, project back) ─► + 
```

Stack $L$ of these, then project the final vector to vocabulary size to get **logits** (one score per
token). Roughly: attention *moves information between positions*, and the MLP *processes it at each position*,
which is where much factual association seems to live. Parameter count is roughly
$12 \cdot L \cdot d_{model}^2$ for the blocks.

## 5. Training objective

Pretraining minimizes **cross-entropy**, the average negative log-probability of each real next token:

$$
\mathcal{L} = -\frac{1}{T}\sum_{t=1}^{T}\log p_\theta(x_t \mid x_{<t})
$$

That's it. Grammar, facts, reasoning patterns and style all emerge from getting better at this one
prediction task over trillions of tokens. Then **post-training** (SFT, RLHF/DPO; Lessons 25–26) turns a
text-continuer into an assistant.

**Why this explains hallucination:** the objective rewards *plausible* continuations. When the model
lacks the fact, the most plausible continuation is still fluent text, so it makes something up.
Nothing in pretraining rewards saying "I don't know".

## 6. Sampling: turning logits into text

$$
p_i = \frac{\exp(z_i/T)}{\sum_j \exp(z_j/T)}
$$

- **Temperature $T$:** below 1 sharpens the distribution (more predictable), above 1 flattens it (more varied).
- **Top-k:** sample only from the k most likely tokens.
- **Top-p (nucleus):** sample from the smallest set of tokens whose probabilities add up to p.

Important for this project: **the newest Claude models no longer accept `temperature`, `top_p` or
`top_k`.** The provider controls sampling, and you steer behavior with prompts, effort level and structured
outputs. You'll still set these parameters yourself when serving open models (Lesson 28) and in `tinyagent/`.

## 7. Context windows and the KV cache

During generation, each new token needs the keys and values of every earlier token. Recomputing them
would be wasteful, so they're cached (the **KV cache**). Its memory cost:

$$
\text{KV bytes} = 2 \cdot L \cdot n_{kv\_heads} \cdot d_{head} \cdot n_{tokens} \cdot \text{bytes per value}
$$

This is why long contexts eat GPU memory, why the **prefill** (reading the prompt) and **decode**
(writing the answer) phases have different speeds, and why **prompt caching** works: a provider can reuse the KV
cache for an identical prompt prefix. Our Aristotle system prompt plus tool definitions are a perfect
prefix to cache.

## 8. Long context isn't perfect memory

Even inside the window, models use information unevenly. *Lost in the Middle* showed accuracy
drops when the relevant passage sits in the middle of a long input. RAG design takes this into account:
send fewer, better passages and order them deliberately (Lesson 09).

## In AristotleX

- Token counts set the budget: how many passages fit, and what each turn costs.
- The Greek lexicon tool (Phase 4) and the Greek originals (Phase 2) need token-cost awareness.
- The system prompt and tools form a stable prefix, so the design supports prompt caching (Lesson 04).

## Trade-offs

- **Bigger context vs. retrieval:** a bigger window is simpler but costs $O(n^2)$ attention, more money and more latency,
  and attention to the middle is weaker. Retrieval is more complex but cheaper and more precise.
- **Bigger models vs. smaller + tools:** bigger models know more facts. Smaller models with retrieval and tools can
  match them on grounded tasks at a fraction of the cost.

## Beyond our scope

- **Mixture-of-Experts:** only some MLP "experts" run for each token. More parameters at the same compute per token.
- **State-space models / linear attention** (Mamba and others): alternatives to $O(n^2)$ attention.
- **Mechanistic interpretability:** reverse-engineering which circuits implement which behavior.

## Read

1. Vaswani et al., 2017, *Attention Is All You Need*, arXiv:1706.03762.
2. Jay Alammar, *The Illustrated Transformer* (blog): the best visual explanation.
3. Andrej Karpathy, *Let's build GPT: from scratch, in code, spelled out* (YouTube). You've half-done this already.
4. Sennrich et al., 2016, *Neural Machine Translation of Rare Words with Subword Units* (BPE), arXiv:1508.07909.
5. Holtzman et al., 2020, *The Curious Case of Neural Text Degeneration* (nucleus sampling), arXiv:1904.09751.
6. Su et al., 2021, *RoFormer: Enhanced Transformer with Rotary Position Embedding*, arXiv:2104.09864.

## Assessment

**Concepts**
1. Explain in your own words why a next-token objective produces hallucinations, and why RAG helps but doesn't fully fix them.
2. Why is attention divided by $\sqrt{d_k}$? What would go wrong without it?
3. A 32-layer model with 8 KV heads of dimension 128 runs in fp16. How much KV cache memory does one 100k-token
   conversation need? Show your working.
4. Why does prompt caching need the cached part to be a *prefix*?

**Code**: In `tinyagent/`, add a `temperature` and a `top_p` option to generation (if they aren't already there). Generate
from the same prompt at T = 0.2, 1.0 and 1.5 and describe what changes. Write a test that top-p = 1.0 with T = 1.0
reproduces plain sampling given the same seed.

**Design**: Estimate how many tokens the Nicomachean Ethics is (about 100k English words). Could it fit in one prompt?
What would each question cost compared with RAG sending 8 passages of 400 tokens? (Use the current per-token
price from the provider's pricing page.)
