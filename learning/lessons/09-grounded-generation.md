# Lesson 09: Grounded generation and citations

> Modules: M6 · Roadmap: Phase 0 (stub retrieval → citations), Phase 1 (real retrieval wired in) · Owner: Thread 3 (Mind)

Retrieval finds the evidence. Generation has to **use it, only it, and show where each claim came from.**

---

## 1. The prompt layout

```
[system]   persona + method + grounding rules  (stable → cache it)
[passages] <passage id="p3" work="Nicomachean Ethics" loc="1097b22-1098a20">…</passage> × k
[history]  the earlier turns (Lesson 21)
[user]     the current question                 (last, after the documents)
```

Each choice is deliberate:
- **Stable content first** gives prompt-cache hits (Lesson 04).
- **Passages before the question** works better for long inputs.
- **Ids on passages** let the model cite precisely, and let *you* check the citations.

## 2. How many passages, in what order?

- **k:** more passages raise recall but add noise, cost and distraction. Typical: 5–10 after reranking. Tune k on the end-to-end eval.
- **Order:** models attend best to the **start and end** of the context (*Lost in the Middle*). Put the strongest
  passages first, and possibly repeat or summarize the best one near the end.
- **Deduplicate** overlapping chunks before building the prompt.
- **Group by work** so the model sees each argument whole.

## 3. Citations

Two ways to do it:

| | Prompted citations | API-native citations |
|---|---|---|
| How | instruct "cite as [Work locator]" or "[p3]" | send passages as document blocks with citations enabled. The API returns the cited spans |
| Pros | full control of format | citations point to exact character spans and are checkable by construction |
| Cons | the model can cite the wrong passage, or invent one | ties you to the API's format |

Either way, **verify**:
1. **Existence:** every cited id or locator exists among the passages sent. Do this in code, and it catches fabricated citations.
2. **Support:** the cited passage actually supports the claim. Check with an NLI model or an LLM judge (Lesson 10).

## 4. Abstention: the "I don't know" path

A philosopher who admits the limits of the texts is more credible than one who bluffs. Build it in:
- the prompt gives explicit permission and a way to say it ("the texts before me do not settle this");
- detect weak retrieval (low scores, no passage from the right work) and **tell** the model the evidence is thin;
- the eval set includes unanswerable questions (Lesson 08) and scores correct abstention.

## 5. Parametric knowledge vs. retrieved knowledge

The model already knows a lot about Aristotle. When the passages and its memory disagree, which should win? For
**textual claims** ("Aristotle says…"), the passages, always. For **reasoning and modern context**, the model's general
ability is the whole point. The prompt should draw this line explicitly.

## 6. Context compression

When passages are long, you can (a) extract only the relevant sentences, (b) summarize, or (c) use small-to-big retrieval (Lesson 05)
the other way round. Each step saves tokens but risks dropping the exact phrase a citation needs. For a citation-heavy product, compress carefully.

## 7. Contextual retrieval revisited

Prepending a short summary of each chunk's context (Lesson 05 §7) also helps *generation*: the model sees
"NE Book I, the function argument" instead of an orphaned paragraph.

## In AristotleX

Phase 0: a stub `retrieve()` returns fixed passages, and the answers must cite `[work locator]`. Phase 1: real retrieval is wired in, plus a
**citation verifier in code** (existence check) and an LLM-judge support check in the eval.

## Trade-offs

- **More passages vs. focus:** recall vs. distraction and cost. Measure it.
- **Strict grounding vs. a helpful philosopher:** too strict, and Aristotle can't reason past the passages. Too loose, and he
  hallucinates doctrine. Draw the line by *claim type* (textual vs. argumentative).

## Beyond our scope

- **Attribution research:** formal measures of whether generated text is supported by its sources.
- **Generating with constrained decoding** that forces quotes to be verbatim copies of passage spans.

## Read

1. Liu et al., 2023, *Lost in the Middle: How Language Models Use Long Contexts*, arXiv:2307.03172.
2. Gao et al., 2023, *Enabling Large Language Models to Generate Text with Citations* (ALCE), arXiv:2305.14627.
3. Rashkin et al., 2021, *Measuring Attribution in Natural Language Generation Models* (AIS), arXiv:2112.12870.
4. Anthropic docs, *Citations* (platform.claude.com/docs).

## Assessment

**Concepts**
1. Why put the question *after* the passages, and the system prompt *before* them?
2. Name two ways a citation can be wrong, and how you'd catch each.
3. When should Aristotle trust the passages over his own (parametric) knowledge, and when the reverse?
4. How does including unanswerable questions in the eval change how you'd tune k?

**Code**: Write `learning/exercises/ex09_cite.py` with `check_citations(answer: str, passages: list[dict]) -> dict`
that extracts citations of the form `[Work locator]`, reports any that don't match a provided passage, and reports passages never cited.
Test: one valid citation, one fabricated, one passage unused.

**Design**: Retrieval returns 8 passages, but the top score is far below the usual. Design the full behavior: what the code does,
what the prompt tells the model, and what the user sees.
