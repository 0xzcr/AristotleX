# Lesson 21: Memory and conversation state

> Modules: M15 · Roadmap: Phase 4 (conversation memory: the user's commitments, for elenchus) · Owner: Thread 3 (Mind)

LLM APIs are **stateless**: every request starts from nothing, and you resend whatever the model should "remember".
Memory is therefore an engineering problem: what to keep, in what form, and how to fit it into the context budget.

---

## 1. The context window is working memory

Every turn's prompt competes for the same budget: system prompt + tools + retrieved passages + history + the question + room for the answer.
In a long debate, the history grows until something has to give.

## 2. Strategies

| Strategy | How | Good | Bad |
|---|---|---|---|
| **Full history** | resend everything | perfect recall | cost and latency grow every turn, and it eventually overflows |
| **Sliding window** | keep the last N turns | simple, bounded | forgets the opening definitions, which are often the most important part of a debate |
| **Rolling summary** | summarize older turns into a running summary | bounded, keeps the gist | summaries lose detail and can drift |
| **Server-side compaction** | the API summarizes earlier context automatically near a threshold | no code to maintain | less control over what's kept |
| **Retrieval memory** | embed past turns, retrieve the relevant ones per turn | scales to very long histories | retrieval can miss, and it adds complexity |
| **Structured memory** | extract facts and commitments into a structured store | precise and queryable | the extraction must be right |

Most good systems **combine** them: recent turns verbatim + a summary of older ones + a structured store for what must never be lost.

## 3. The commitment store: AristotleX's special memory

Socrates' and Aristotle's main dialectical weapon is the **elenchus**: get the interlocutor to commit to claims, then show that they contradict each other. That needs a
**structured record of what the user has asserted**:

```json
[{"id": "c1", "turn": 2, "claim": "Pleasure is the only intrinsic good", "status": "asserted"},
 {"id": "c2", "turn": 5, "claim": "Some pleasures are shameful and not worth choosing", "status": "asserted"},
 {"id": "c3", "turn": 7, "claim": "Knowledge is worth having for its own sake", "status": "asserted"}]
```

Each turn: extract the new commitments (structured output), compare them with earlier ones (an LLM or NLI check for contradiction; formal checks where the claims are categorical, Lesson 19),
and give Aristotle the conflicts: *"Earlier you held c1. Now you grant c3. How can knowledge be worth having for its own sake if pleasure is the only intrinsic good?"*

Do the same for **Aristotle's own claims**. That's how he stays consistent (Lesson 23).

## 4. Long-term memory across sessions

Remembering a user across conversations (their level, past debates, positions) makes the tutor much better, but it raises **privacy** questions: tell users what is stored,
let them view and delete it, store the minimum, and never mix one user's memory into another's context.

## 5. Ideas from research

- **MemGPT:** treat the context like RAM and an external store like disk. The model pages information in and out with memory tools.
- **Generative Agents:** a memory stream scored by **recency**, **importance** and **relevance**. The top memories are retrieved each step, and periodic "reflection" condenses memories into higher-level insights.

$$
\text{score}(m) = \alpha \cdot \text{recency}(m) + \beta \cdot \text{importance}(m) + \gamma \cdot \text{relevance}(m, \text{query})
$$

## 6. Memory and prompt caching

Caching needs a stable prefix. Put the system prompt and tools first, then stable memory (the summary, the commitment store), then the recent turns.
Rewriting the summary every turn invalidates everything after it, so update it in batches (e.g. every 10 turns).

## In AristotleX

Phase 4: conversation memory with a commitment store, so Aristotle can catch contradictions (elenchus). The query-rewriting step from Lesson 16 also reads from this memory.

## Trade-offs

- **Verbatim vs. summarized history:** fidelity vs. budget. Commitments should never be summarized away, which is why they get their own store.
- **Automatic vs. explicit memory:** automatic extraction is convenient but can store wrong "facts". Show users what was stored.

## Beyond our scope

- **Memory editing inside model weights** (knowledge editing, e.g. ROME).
- **Personal knowledge graphs** built from long-term interactions.

## Read

1. Packer et al., 2023, *MemGPT: Towards LLMs as Operating Systems*, arXiv:2310.08560.
2. Park et al., 2023, *Generative Agents: Interactive Simulacra of Human Behavior*, arXiv:2304.03442.
3. Plato, *Euthyphro* or *Meno*: read the elenchus in action. It's the behavior this memory exists to support.
4. Anthropic docs, *Compaction* and *Context editing* (platform.claude.com/docs).

## Assessment

**Concepts**
1. Why is a sliding window especially bad for philosophical debates?
2. What goes in the commitment store, and why shouldn't it be part of the rolling summary?
3. How do you order memory components in the prompt to keep prompt-cache hits?
4. Name three privacy obligations if AristotleX remembers users across sessions.

**Code**: Write `learning/exercises/ex21_commitments.py`: a `CommitmentStore` with `add(turn, claim)`, `conflicts(new_claim, contradicts_fn)` (where `contradicts_fn` is injected, so tests
can use a fake), and `render()` producing a compact prompt block. Tests: a conflicting claim is reported with the earlier turn number; `render()` stays under a character budget by keeping the newest items.

**Design**: Design the full memory layout of an AristotleX prompt at turn 40 of a debate: what's verbatim, what's summarized, what's structured, and roughly how many tokens each gets.
