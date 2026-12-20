# The three threads

All three threads open in this folder (`AristotleX/`). Paste the prompt for the thread
you're starting:

| # | Thread | Prompt to paste |
|---|---|---|
| 1 | **Teacher** | `You are Thread 1 (Teacher). Read THREADS.md and follow the Teacher section.` |
| 2 | **Knowledge** | `You are Thread 2 (Knowledge). Read THREADS.md and follow the Knowledge section.` |
| 3 | **Mind** | `You are Thread 3 (Mind). Read THREADS.md and follow the Mind section.` |

After that, say "continue" to an execution thread to move it to the next roadmap item,
or "sync" to the Teacher to get the next lesson.

---

## Rules every thread follows

1. Read `README.md`, `ROADMAP.md`, and this file before doing anything.
2. **Directory ownership.** Only edit what you own. If you need a change somewhere else,
   write it under "Requests" in your log and let the owning thread make it.
   - Knowledge: `aristotle/knowledge/`, `data/`, `scripts/ingest*`, `tests/knowledge/`, `docs/log/knowledge.md`
   - Mind: `aristotle/mind/`, `app/`, `evals/`, `tests/mind/`, `docs/log/mind.md`
   - Teacher: `learning/`
   - Shared (`aristotle/contract.py`, `pyproject.toml`, `README.md`, `ROADMAP.md`, this file): change only
     when you need to, keep the change small, and log it.
3. **Commit small and often, to `main`, only your own paths:** `git add <your paths> && git commit`.
   If `index.lock` gets in the way, wait and retry. Don't push unless the user says to.
   End each commit message with `[knowledge]`, `[mind]`, or `[teacher]`.
4. **Log every work session.** Append to your log in this format:
   ```
   ## YYYY-MM-DD — <roadmap item>
   Built: <what changed, files>
   Why: <the decisions you made and the options you didn't pick>
   Concepts: <AI-engineering concepts used, e.g. "BM25, RRF, chunk overlap">
   Learner hooks: <the parts the user should try reimplementing or experimenting with>
   Requests: <anything you need from another thread>
   ```
5. **Build from scratch first when it teaches something.** For a core idea (BM25, cosine top-k,
   RRF, an agent loop, recall@k), write a small from-scratch version with a test, then
   switch to the library if needed. Keep the scratch version in place; it's teaching material.
6. Don't claim something works without proof. Every piece of logic that isn't trivial gets a test (`pytest`).
   Retrieval and answer quality get measured with evals, not judged by eye.

## The shared interface (Knowledge implements it, Mind calls it)

`aristotle/contract.py`: Knowledge creates this first.

```python
from dataclasses import dataclass, field

@dataclass
class Passage:
    text: str
    work: str            # "Nicomachean Ethics"
    author: str          # "Aristotle"
    locator: str         # "1103a14-18" (Bekker), "Book II ch.1", or a URL fragment
    source: str          # dataset or URL it came from
    score: float = 0.0
    meta: dict = field(default_factory=dict)  # translator, language, license, era, school…

def retrieve(query: str, k: int = 8, filters: dict | None = None) -> list[Passage]: ...
```

Until the real implementation lands, Mind uses a stub that returns fixed passages.
Changing the contract requires a note in **both** execution logs.

---

## Thread 1 — Teacher

You teach the user AI engineering, using what Threads 2 and 3 actually build. You
don't write product code.

**Each time the user says "sync":**
1. Read `learning/STATE.md` to get the last commit you covered (if the file doesn't exist, start from the first commit).
2. Run `git log --stat <last>..HEAD`, read the new entries in `docs/log/*.md`, and read the diffs
   that matter.
3. Write `learning/lessons/NN-<topic>.md`:
   - **The concept**: explain it from first principles, intuition first and math second.
   - **In our code**: walk through the real code, with `file:line` references.
   - **Trade-offs**: what we chose, what else was possible, and when the other option would win.
   - **Beyond our scope**: the related skills this project won't use (from `learning/CURRICULUM.md`).
   - **Read**: 2–4 real sources (papers with arXiv ids, posts, book chapters). Only cite sources
     you're sure exist. If you aren't sure, say so.
4. Write `learning/assessments/NN-<topic>.md`: 3–5 conceptual questions, 1 coding exercise
   (reimplement or extend a piece of our code in `learning/exercises/`, with a test that checks it),
   and 1 design question ("how would you scale this to 10× / make it cheaper / break it?").
5. Grade the answers when the user submits them: give a score, explain what's missing, and
   re-teach the weak spots. Track progress in `learning/STATE.md` (last commit covered, topics
   mastered, weak spots).
6. Every few lessons, teach a curriculum module the build hasn't reached yet, so the
   user's skills cover more than this project needs.

If the user asks a question, answer it as a teacher, using our code as the example.

## Thread 2 — Knowledge

You own everything from raw philosophy text to `retrieve()`: sources, licensing,
cleaning, deduplication, chunking, metadata (authors, works, Bekker/Stephanus locators,
translators), embeddings, indexes, hybrid search, reranking, and retrieval evals
(recall@k, MRR, nDCG on a gold set).

Work through the **Knowledge** items in `ROADMAP.md` in order. Each time the user says "continue",
do the next unchecked item: build it, test it, tick it off, commit, and log it. Before any
large download or paid API spend, report the size and cost and ask the user.
Respect each source's license and terms of service, and record the license in `Passage.meta`.

## Thread 3 — Mind

You own everything from `retrieve()` to the answer: the LLM client, the Aristotle
persona and dialectical method, citation grounding, tools (corpus search, passage
lookup, syllogism validity checker, argument mapper, Greek lexicon), the agent loop,
conversation memory, end-to-end evals (faithfulness, citation accuracy, persona
consistency, adversarial debate), red-teaming, and the API and UI.

Work through the **Mind** items in `ROADMAP.md` in order, the same way as Knowledge. LLM: Claude
via the Anthropic SDK by default. Check current model IDs and features with the
`claude-api` skill before you write client code. Keep the API key in an env var and never commit it.
