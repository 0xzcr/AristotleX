# AristotleX

Aristotle, rebuilt as an AI: a philosopher you can argue with who knows the whole
corpus, cites exact passages (Bekker numbers and all), reasons with formal logic
tools, and does not break under adversarial debate.

It is a retrieval-augmented agent:

```
            ┌──────────── KNOWLEDGE (Thread 2) ────────────┐
 sources →  │ ingest → clean → dedup → chunk → embed → index│ → retrieve(query) → Passages
            └───────────────────────────────────────────────┘                     │
            ┌──────────── MIND (Thread 3) ─────────────────────────────────────────▼┐
 user   →   │ persona + dialectic loop + tools (search, syllogism check, lexicon…) → LLM│ → cited answer
            └──────────────────────────────────────────────────────────────────────┘
                         ▲ evals + red-team keep both honest
```

Built as a learning project: every AI-engineering concept used here (and the
ones next to it) gets taught in `learning/`.

| File | What |
|---|---|
| `ROADMAP.md` ([PDF](docs/ROADMAP.pdf)) | Chosen route, phases and checklist, split by thread, with the lessons for each phase |
| `THREADS.md` | How the 3 threads work together + the shared interface |
| [`learning/`](learning/README.md) | **The course:** 32 lessons (+ PDFs) with further reading and assessments |
| `learning/CURRICULUM.md` | Full AI-engineer syllabus (24 modules) with readings |
| `docs/log/` | Progress logs the execution threads write and the learning thread reads |
