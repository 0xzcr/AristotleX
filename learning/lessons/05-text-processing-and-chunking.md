# Lesson 05: Text processing and chunking

> Modules: M6, M7 · Roadmap: Phase 0 (one work), Phase 1 (chunking experiments) · Owner: Thread 2 (Knowledge)
> Written ahead of the build.

Search returns chunks. If a chunk is noisy, cut mid-argument, or missing its citation, no ranking
algorithm and no LLM can rescue it. **Retrieval quality is mostly decided here.**

---

## 1. Cleaning

Raw sources are dirty in source-specific ways:

| Source | Noise to remove | Structure to keep |
|---|---|---|
| Project Gutenberg | license header/footer, transcriber notes, line-wrapping at 70 chars | book / chapter headings, footnote markers |
| Perseus (XML/TEI) | markup | Bekker / Stephanus numbers as attributes. Gold for citations |
| HTML encyclopedias | navigation, ads, reference lists | section headings, the article title |
| PDFs | page headers/footers, page numbers, hyphenation at line breaks, two-column layouts, footnotes mixed into the body | section headings, if the parser can recover them |

**Unicode normalization.** The same character can be encoded several ways (e.g. Greek letters with
breathing marks and accents, or "ﬁ" ligatures). Normalize (NFC for display; NFKC, plus accent stripping, for search keys),
or "εὐδαιμονία" in one source won't match the same word in another.

**Keep the raw text.** Store raw → cleaned as separate stages, so you can re-clean without
re-downloading and debug what the cleaner did.

## 2. Why chunk at all?

- Embedding models have input limits, and a single vector can't represent a whole book.
- The LLM's context holds a handful of passages, not the corpus.
- Precision: you want *the* paragraph that answers the question, not a chapter that contains it somewhere.

## 3. Chunking strategies

| Strategy | How | Strength | Weakness |
|---|---|---|---|
| **Fixed-size** | every N tokens | simple, uniform | cuts arguments and sentences anywhere |
| **Fixed + overlap** | every N tokens, sharing M tokens with the neighbor | arguments at a boundary survive in one chunk | duplicated text, a bigger index |
| **Recursive** | split on paragraphs, then sentences, then words, until under N | respects natural boundaries | uneven sizes |
| **Structural** | split on the document's own units (chapter, section, Bekker span) | clean units *and* clean citations | depends on parsing structure correctly |
| **Semantic** | split where the embedding similarity between neighboring sentences drops | follows topic shifts | slower, and thresholds need tuning |

**For AristotleX, structural chunking is the obvious choice.** Aristotle's text is addressed by Bekker
page/column/line (e.g. *Nicomachean Ethics* 1097b22). Plato uses Stephanus numbers (e.g. *Republic* 514a). Chunks aligned to
these give exact, verifiable citations for free. Use recursive splitting only inside sections that are too long.

## 4. Chunk size: the central trade-off

- **Too small** (1–2 sentences): precise matches, but the chunk loses its argument and the
  referents ("this", "the former") point at nothing.
- **Too large** (whole chapters): context is kept, but the embedding blurs many topics into one vector, and the
  prompt fills up fast.
- Typical range: **200–800 tokens**. The only honest way to choose is to **measure recall@k on the gold
  set for several sizes** (Phase 1 item). Expect the best size to depend on the question type.

## 5. Small-to-big (parent–child) retrieval

You can get both precision and context: **index small chunks** (precise matching) but **return their parent**
(the surrounding section) to the LLM. A variant, *sentence-window* retrieval, returns the matched sentence plus
N neighbors. This works well for philosophy, where a single sentence matches but the argument spans a page.

## 6. Metadata attached to every chunk

The `Passage` contract carries: `work`, `author`, `locator`, `source`, plus `meta` (translator, language, license,
section heading, document type). Metadata is how you:
- **cite** (locator),
- **filter** ("Aristotle's own words", "only Ross's translation"),
- **weight fields** (BM25F uses the heading as a field: Lesson 06),
- **trace provenance** (which file and parser produced this chunk; essential for debugging and for Lesson 22's poisoning checks).

## 7. Contextual chunk headers

A chunk saying "But this is impossible, as we showed" means nothing on its own. Two fixes:
- **Prepend a header** before indexing: `Nicomachean Ethics › Book I › ch. 7 (the function argument)`.
- **Contextual retrieval** (Anthropic, 2024): have an LLM write a one-sentence summary of the chunk's context within the
  document and prepend it before embedding and BM25 indexing. Reported to cut retrieval failures substantially. Phase 3 item.

## In AristotleX

Phase 0: one work (NE, Gutenberg Ross translation), cleaned and chunked by section, keeping Bekker numbers where
present. Phase 1: a chunking experiment comparing fixed, structural and semantic on recall@k.

Note: the Gutenberg Ross text may not include Bekker numbers inline. Perseus' TEI XML does. Thread 2 may need
to align the two, which is a nice small problem in itself.

## Trade-offs

- **Overlap:** it improves recall at boundaries but duplicates content, so the same text can appear twice in the top-k.
  Deduplicate results by span.
- **Structural chunking:** best quality, but every source needs its own parser. The engineering cost grows with the number of sources.

## Beyond our scope

- **Layout-aware PDF parsing** (detecting columns, tables, figures) with ML-based parsers.
- **Late chunking:** embed the whole document with a long-context embedder first, then pool the token embeddings per chunk,
  so each chunk's vector "knows" its context.

## Read

1. Anthropic, 2024, *Introducing Contextual Retrieval* (anthropic.com/news/contextual-retrieval).
2. Unicode Standard Annex #15, *Unicode Normalization Forms*: what NFC/NFD/NFKC actually do.
3. Pinecone Learn, *Chunking Strategies for LLM Applications*: a practical overview.
4. Perseus Digital Library documentation on its TEI XML and canonical citation schemes.

## Assessment

**Concepts**
1. Give a concrete AristotleX question where 100-token chunks fail, and one where 2,000-token chunks fail.
2. Why can overlap cause the *same* passage to fill two of your top-5 slots, and how do you prevent it?
3. Explain small-to-big retrieval and why it suits philosophical arguments.
4. Why normalize Unicode? Give a Greek example.

**Code**: Write `learning/exercises/ex05_chunk.py` with `chunk(text, max_tokens, overlap)` using whitespace "tokens" that
(a) never splits inside a sentence unless the sentence alone exceeds `max_tokens`, and (b) applies overlap in whole sentences.
Test: no chunk exceeds the limit (except single oversized sentences), and consecutive chunks share exactly the overlap.

**Design**: Plato's dialogues alternate speakers. How would you chunk them? Should a chunk record who is speaking? Why might
"Socrates says X" vs. "Thrasymachus says X" matter enormously to a philosopher bot?
