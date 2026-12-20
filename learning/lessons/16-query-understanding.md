# Lesson 16: Query understanding: rewriting, decomposition, HyDE, routing

> Modules: M11 · Roadmap: Phase 3 (query rewrite / decompose / HyDE / route; multi-hop) · Owner: Thread 3 (Mind)

Users don't write search queries. They write "ok but what about his view on it, compared to that Kant guy?" This lesson covers turning
what users say into what retrieval needs.

---

## 1. Conversational reformulation

In a multi-turn conversation, the latest message is often meaningless on its own:
> Turn 1: "What is Aristotle's doctrine of the mean?" … Turn 3: "Does it apply to justice too?"

Before retrieving, rewrite it into a **standalone query** using the history: *"Does Aristotle's doctrine of the mean apply to the virtue of justice?"*
This is one cheap LLM call, and among the highest-value fixes in conversational RAG.

## 2. Query rewriting and expansion

- **Rewrite** into the corpus's vocabulary: modern phrasing → terms the translations use ("happiness / eudaimonia / flourishing").
- **Multi-query:** generate 3–5 paraphrases, retrieve for each, and fuse with RRF (Lesson 14). It's robust to any single bad phrasing.
- **Extract metadata:** "in the *Politics*" → filter `work = Politics`. "What did the Stoics say" → filter `school = Stoic`.

## 3. Decomposition (multi-hop)

"How would Aristotle answer Kant's objection that virtue ethics gives no action guidance?" needs at least:
1. Kant's objection (or its standard modern version),
2. Aristotle on *phronesis* (practical wisdom) and particular judgment,
3. Aristotle on the role of rules and laws.

Decompose → retrieve per sub-question → combine. Variants: **self-ask** (the model asks itself follow-up questions in sequence) and **iterative retrieval**
(retrieve, read, decide what's missing, retrieve again). The iterative version is agentic, and leads into Lesson 18.

## 4. HyDE: search with a hypothetical answer

Questions and answers look different, so their embeddings don't always land close. **HyDE** has the LLM write a *hypothetical* answer passage
(possibly wrong in its details), embeds **that**, and searches with it. The fake answer lives in "answer space", near real answers.

Good for conceptual questions. Risky when the model's hypothetical answer is confidently wrong and pulls retrieval toward a misconception.
Fuse HyDE results with plain query results to hedge.

## 5. Step-back prompting

Before answering a specific question, retrieve for a **more general** one: "Why does Aristotle think the courageous person feels fear?" → step back to
"What is Aristotle's general account of virtue and emotion?" Retrieving for both gives the principle *and* the detail.

## 6. Routing

Classify the query's **intent** first, then pick the path:

| Intent | Example | Route |
|---|---|---|
| exact citation | "NE 1094a1" | direct locator lookup, no search |
| primary text | "What did Aristotle say about friendship?" | hybrid search, filter `type = primary`, `author = Aristotle` |
| scholarship | "How do scholars interpret the function argument?" | filter `type = secondary` |
| comparison | "Aristotle vs. Plato on the Forms" | decompose, one search per thinker |
| casual / no retrieval | "Hello! Who are you?" | skip retrieval entirely |
| out of scope | "What's the weather?" | in-character redirect |

A router can be an LLM call with structured output, a small classifier, or rules for the obvious cases (a regex for Bekker numbers).

## 7. Cost and latency

Each technique adds an LLM call (about 300–1,000 ms). Don't stack them all. Use routing to apply them only where they help, run independent calls **in parallel**,
use a lower effort setting for these small tasks, and measure the end-to-end gain on the eval set.

## In AristotleX

Phase 3 (Mind): rewrite, decompose, HyDE, and route by intent, plus multi-hop retrieval for questions like "how does Aristotle's view on X answer Kant's objection Y".

## Trade-offs

- **Better recall vs. added latency and cost:** every rewrite is a model call before retrieval even starts.
- **HyDE:** it helps conceptual queries but can import the model's misconceptions. Hedge with fusion.

## Beyond our scope

- **Query auto-completion and spelling correction** in search UIs.
- **Learned query rewriters** trained with RL on retrieval reward.

## Read

1. Gao et al., 2022, *Precise Zero-Shot Dense Retrieval without Relevance Labels* (HyDE), arXiv:2212.10496.
2. Zheng et al., 2023, *Take a Step Back: Evoking Reasoning via Abstraction in Large Language Models*, arXiv:2310.06117.
3. Ma et al., 2023, *Query Rewriting for Retrieval-Augmented Large Language Models*, arXiv:2305.14283.
4. Press et al., 2022, *Measuring and Narrowing the Compositionality Gap in Language Models* (self-ask), arXiv:2210.03350.

## Assessment

**Concepts**
1. Why does "Does it apply to justice too?" fail as a retrieval query? What fixes it?
2. When does HyDE help, and when can it hurt?
3. Design the router's output schema for AristotleX (fields and types).
4. Three rewrite calls in sequence add 2 seconds. What two changes cut that?

**Code**: Write `learning/exercises/ex16_route.py` with a rule-based `route(query) -> dict` that detects Bekker locators (e.g. `1094a1`, `1097b22-24`) and
Stephanus locators (e.g. `514a`, `Republic 327a`), returning `{"intent": "exact_citation", ...}` for them and `{"intent": "search"}` otherwise.
Tests with 6 positive and 4 negative examples (including tricky ones like "the year 1094").

**Design**: Take the Kant question from §3. Write out the full plan: sub-queries, filters, fusion, and how the final prompt presents evidence from both thinkers.
