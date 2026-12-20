# Lesson 01: Engineering setup for AI projects

> Modules: M1 · Roadmap: Phase 0 · Owner: both execution threads
> Written ahead of the build. On each "sync", the Teacher adds "In our code" references.

AI projects fail more often from sloppy engineering than from bad models. You can't keep
changing a prompt or a chunk size if you can't trust your environment, your tests and your
measurements. This lesson covers the base everything else is built on.

---

## 1. Reproducible environments

A Python project needs three things pinned down: **the interpreter version**, **the dependencies**, and
**the exact versions of those dependencies**.

| Tool | What it does | Use it when |
|---|---|---|
| `python -m venv .venv` + `pip` | Isolated environment, built into Python | Always available, no install needed. Our fallback today |
| `uv` | A fast Rust replacement for pip/venv/pip-tools, with a lockfile | The modern default for new projects |
| `conda` | Manages non-Python libraries too (CUDA, MKL) | Heavy scientific / GPU setups |
| Docker | Freezes the whole operating system layer | Deployment, and "works on my machine" bugs |

`pyproject.toml` is the single file describing the project: name, Python version, dependencies, tool
config (pytest, ruff). A **lockfile** (`uv.lock`, or `requirements.txt` from `pip freeze`) records the
exact versions resolved, so that next month's install is identical to today's.

**Why it matters for AI work:** ML libraries change behavior between minor versions (tokenizers,
embedding defaults, numerical kernels). An eval score that moves because a library updated
silently is the worst kind of bug: you'll blame your own change.

## 2. Project layout

```
AristotleX/
  pyproject.toml
  aristotle/            # the importable package
    contract.py         # shared interfaces (Passage, retrieve)
    knowledge/          # Thread 2
    mind/               # Thread 3
  tests/                # pytest, mirrors the package
  evals/                # eval sets + runners (slow, cost money)
  scripts/              # one-off CLIs: ingest, build index
  data/                 # raw + processed corpora (not committed if large)
```

Rule: **code in the package, entry points in scripts, never logic in notebooks.** Notebooks are great for
exploring, but they hide state and are impossible to test.

## 3. Types and dataclasses

Type hints are documentation the tools can check. Dataclasses are the simplest way to define a record:

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)          # frozen: hashable and immutable, so it's safe to cache
class Passage:
    text: str
    work: str
    locator: str
    score: float = 0.0
    meta: dict = field(default_factory=dict)   # never use a mutable {} as a default directly
```

At **trust boundaries** (API inputs, LLM JSON outputs, files from the web) use validation such as
`pydantic`. Inside the program, plain dataclasses are enough.

## 4. Testing AI code

Two kinds of tests, which must stay separate:

| | Unit tests (`tests/`) | Evals (`evals/`) |
|---|---|---|
| Checks | that logic is *correct* | that quality is *good enough* |
| Deterministic? | Yes | No: models are stochastic |
| Speed / cost | Milliseconds, free | Minutes, costs API money |
| Run | On every change | On meaningful changes and in CI with thresholds |
| Example | "BM25 gives 0 to docs with no query terms" | "recall@5 ≥ 0.85 on the gold set" |

Unit-test the code *around* the model: parsers, chunkers, ranking math, prompt assembly, tool
argument validation. Use **fakes** for the LLM in unit tests: a function that returns canned text. Never
call a real API from a unit test.

**Golden-file tests** suit prompt assembly: save the exact prompt your code builds for a fixed
input, then fail the test if it changes unexpectedly.

## 5. Config and secrets

The Twelve-Factor rule: **configuration lives in the environment.** API keys go in environment variables
(or a `.env` file listed in `.gitignore`), never in code and never in git. Once a key has been committed,
treat it as leaked: rotate it, because deleting the commit doesn't remove it from history or from forks.

## 6. Logging, not print

AI systems need a record of what happened: which passages were retrieved, the exact prompt, token counts, latency.
Use `logging` (or structured JSON logs) from day one. This becomes **tracing** in Lesson 29.

## 7. Profiling and async

- **Profile before optimizing.** `python -m cProfile -s cumtime script.py`, or `time.perf_counter()`
  around stages. In RAG the slow part is almost never where you'd guess: it's usually
  embedding during ingestion, or the network round-trip to the LLM.
- **Async** (`asyncio`) helps when you're waiting on the network (many API calls at once, as in
  evals). It doesn't help CPU-bound work (embedding on the CPU, BM25 scoring). For that, use
  multiprocessing or vectorize with numpy.

## 8. Reproducibility of experiments

Every experiment record should answer: *which code (git SHA), which data (corpus version/hash),
which config (chunk size, k, model id), which seed, what result.* A plain `results.jsonl`
appended per run is enough to start with. Without this you can't answer "why did recall drop?"

## In AristotleX

Phase 0's first Knowledge item is exactly this lesson: `pyproject.toml`, the package layout,
`contract.py`, pytest. `uv` isn't installed on this machine, so the threads use `venv` + `pip`.

## Trade-offs

- **uv vs. pip:** uv is roughly 10–100× faster and has proper lockfiles. pip needs no install. Both are fine.
- **Strict typing (mypy/pyright) vs. none:** it catches real bugs in data pipelines, but costs friction
  early on. A good middle ground: type the public interfaces (`contract.py`) strictly.

## Beyond our scope

- **Monorepos and packaging for distribution** (wheels, PyPI).
- **Data versioning tools** (DVC, lakeFS) for when corpora reach hundreds of GB.
- **Experiment trackers** (MLflow, Weights & Biases), which become worth it once you train models (Lesson 25).

## Read

1. Ramalho, *Fluent Python*, 2nd ed.: chapters on data class builders and type hints.
2. *The Twelve-Factor App* (12factor.net): especially III (Config) and XI (Logs).
3. pytest documentation: "How to use fixtures".
4. Sculley et al., 2015, *Hidden Technical Debt in Machine Learning Systems* (NeurIPS). Short, and
   still the best explanation of why ML code rots.

## Assessment

**Concepts**
1. Why is a lockfile more important in an ML project than in a typical web app? Give a concrete failure.
2. Classify each as unit test or eval: (a) the chunker never splits inside a Bekker line; (b) answers cite
   real passages 95% of the time; (c) the prompt builder escapes `</passage>` inside retrieved text.
3. You pushed an API key to GitHub and deleted it in the next commit. Are you safe? What do you do?
4. Your eval run takes 40 minutes, almost all of it spent waiting on 2,000 sequential API calls. What's the fix, and why
   wouldn't the same fix speed up computing embeddings on the CPU?

**Code**: Write `learning/exercises/ex01_runlog.py`: a function `log_run(path, config: dict, metrics: dict)`
that appends one JSON line containing the current git SHA (`git rev-parse HEAD`), a UTC timestamp, the config and the metrics.
Write a test that calls it twice and checks that there are two lines with the right keys.

**Design**: Thread 2 changes the chunk size and recall@5 goes from 0.81 to 0.86. List everything you'd
need recorded to be sure the improvement came from the chunk size and not something else.
