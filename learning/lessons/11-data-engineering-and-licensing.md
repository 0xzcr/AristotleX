# Lesson 11: Data engineering and licensing for LLM corpora

> Modules: M7 · Roadmap: Phase 2 (source inventory, ingestion pipeline, metadata) · Owner: Thread 2 (Knowledge)

"Millions of philosophy materials" is a data engineering project first and an AI project second.

---

## 1. Sourcing and licensing: first, not last

Before downloading anything, answer: **may we use this, and for what?**

| Status | Meaning | Philosophy examples |
|---|---|---|
| **Public domain** | free to use | ancient texts themselves; translations old enough to be out of copyright (often pre-1929 in the US, but rules vary by country) |
| **Open licenses** | free *with conditions* | CC BY (attribute), CC BY-SA (attribute + share alike), CC BY-NC (non-commercial only) |
| **Terms of service** | the site's rules, even for free content | some encyclopedias forbid bulk downloading or reuse. Read them |
| **Copyrighted** | needs permission | most modern translations, journal articles, academic books |

Rules for AristotleX:
- Record the **license per document** in `Passage.meta` (the THREADS.md rule).
- Respect `robots.txt` and rate limits. Prefer official bulk dumps or APIs over scraping.
- **Never use pirated collections**, whatever ends up in training datasets online.
- For RAG, you show passages to users, so attribution and license display matter even for open content.

## 2. Where good philosophy data lives

| Source | What | Notes |
|---|---|---|
| Perseus Digital Library | Greek/Latin originals + translations, TEI XML with canonical citations | licensed for reuse (check per text). The best source for locators |
| Project Gutenberg | public-domain translations (Ross, Jowett, …) | plain text. Strip the boilerplate |
| Wikisource | public-domain texts, community-proofread | varied formats |
| Internet Encyclopedia of Philosophy | peer-reviewed articles | check its terms |
| PhilArchive / open-access journals | modern scholarship | per-paper licenses |
| Stanford Encyclopedia of Philosophy | the top reference | **its terms restrict reuse**. Linking to it may be fine where bulk indexing isn't. Ask permission |

## 3. Pipeline design

```
fetch → raw/ (immutable, as downloaded) → parse → clean → normalize → chunk → processed/ (Parquet) → index
```

Properties that make a pipeline hold up:
- **Idempotent:** running a stage twice gives the same result, so re-running is always safe.
- **Resumable:** a crash at document 40,000 doesn't restart from zero. Track done-ness per document (by content hash).
- **Stage outputs on disk:** debug each stage on its own, and re-run only the stages after a change.
- **Per-source parsers, one shared schema** ("specialize at ingestion, standardize at ranking").
- **Provenance on every record:** source URL, fetch date, parser version, license, content hash.

## 4. Formats

- **Parquet:** columnar, compressed, typed, fast to scan. The standard for processed corpora. Read it with pandas, polars, pyarrow or DuckDB.
- **JSONL:** easy to inspect and append to. Fine for small data and logs.
- **DuckDB:** SQL directly over Parquet files, which is perfect for corpus analytics ("how many tokens per author?").

## 5. Quality filtering

Not everything you fetch deserves indexing. Common filters:
- **Heuristics:** minimum length, fraction of alphabetic characters, repeated lines, leftover boilerplate.
- **Language ID:** route Greek, Latin and German to the right analyzers or embedders.
- **Classifier-based mining:** train a small classifier to score "is this substantive philosophy?" and keep the high-scoring
  text. That's how FineWeb-Edu picked educational pages out of web crawls, and how you'd mine philosophy from web-scale data (Lesson 27).

## 6. Documenting the dataset

Write a **datasheet**: what's in it, where it came from, how it was cleaned, known gaps and biases (e.g. "Western canon
over-represented; Indian and Chinese philosophy under-represented; translations mostly pre-1929"). Future you, and anyone
evaluating AristotleX, needs this.

## In AristotleX

Phase 2: a source inventory with licenses → a resumable, idempotent ingestion pipeline → normalized Parquet → rich metadata
(author, work, era, school, translator, language, locator scheme). Thread 2 must report download sizes and ask before large pulls.

## Trade-offs

- **Breadth vs. cleanliness:** every new source adds a parser to maintain and new noise. Add sources in order of value per unit of effort.
- **Old public-domain translations vs. modern ones:** freely usable, but archaic vocabulary (which dense search helps with) and sometimes outdated scholarship.

## Beyond our scope

- **Distributed processing** (Spark, Ray, Dask) for terabyte-scale corpora.
- **Data contracts and orchestration** (Airflow, Dagster, Prefect) for scheduled production pipelines.
- **Legal detail:** fair use and text-and-data-mining exceptions differ by country. Real deployments need a lawyer, not a lesson.

## Read

1. Penedo et al., 2023, *The RefinedWeb Dataset for Falcon LLM*, arXiv:2306.01116: web-scale filtering and dedup.
2. Penedo et al., 2024, *The FineWeb Datasets: Decanting the Web for the Finest Text Data at Scale*, arXiv:2406.17557.
3. Gebru et al., 2018, *Datasheets for Datasets*, arXiv:1803.09010.
4. Longpre et al., 2023, *The Data Provenance Initiative: A Large Scale Audit of Dataset Licensing & Attribution in AI*, arXiv:2310.16787.
5. Creative Commons, *About CC Licenses* (creativecommons.org).

## Assessment

**Concepts**
1. What makes a pipeline idempotent, and why does it matter when your ingestion crashes at document 40,000?
2. A translation is on a free website. Can you index it? What do you check?
3. Why keep `raw/` immutable instead of cleaning in place?
4. How would a "philosophy quality" classifier work, and what's the risk if it's trained only on the Western canon?

**Code**: Write `learning/exercises/ex11_resume.py` with `process_all(docs, process_fn, state_path)` that skips documents whose content hash
is already recorded in `state_path`, records each success, and survives a crash halfway. Test: simulate a crash on doc 3 of 5, re-run, and check
that each doc was processed exactly once overall.

**Design**: Draft the source inventory table for AristotleX's Phase 2: 6 sources, each with format, license, estimated size, locator scheme and parser difficulty.
