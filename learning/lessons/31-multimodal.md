# Lesson 31: Multimodal AI: vision, OCR, document images, speech

> Modules: M23 · Roadmap: beyond the current roadmap. Natural AristotleX extensions: scanned editions, manuscripts, a voice Aristotle

Text is only part of the philosophical record: scanned critical editions (Bekker's 1831 Berlin edition gave us the Bekker numbers), medieval manuscripts, papyri, and spoken
lectures and debates. Multimodal models open these up.

---

## 1. CLIP: images and text in one space

CLIP trains an image encoder and a text encoder **contrastively** on hundreds of millions of (image, caption) pairs. It's the same InfoNCE idea as text embeddings (Lesson 07):
matching pairs together, non-matching pairs apart. The result is a shared embedding space for **text-to-image search** and zero-shot image classification
("a photo of a manuscript page" vs. "a photo of a statue").

## 2. Vision-language models (VLMs)

The typical architecture: **vision encoder** (often CLIP-like) → **projector** (maps image features into the LLM's embedding space) → **LLM**. LLaVA showed a simple version works well
when trained on instruction data about images. Frontier models now take images (and PDFs) natively: you can send a scanned page and ask questions about it.

## 3. OCR: turning scans into text

| Approach | Strengths | Weaknesses |
|---|---|---|
| Classic OCR (Tesseract) | free, fast, local | struggles with old typefaces, layouts, polytonic Greek |
| Specialized/trained OCR models | can be trained on a specific script or edition | needs labeled data |
| **VLM-based OCR** | understands layout, footnotes, columns. Often the best on hard pages | cost per page, and possible **hallucinated text** where the scan is unclear |

For a citation product, **OCR errors become citation errors.** Validate OCR on a sample against ground truth, measure the **character error rate (CER)**, and keep the page image linked to every chunk so a human can check it.

## 4. Retrieving document images directly: ColPali

Instead of OCR → text → embeddings, **ColPali** embeds **page images** directly with a VLM, as one vector per image patch, and retrieves with late interaction (MaxSim, Lesson 15).
Layout, tables and figures are kept, and there's no OCR pipeline to maintain. It suits scanned critical editions where the apparatus and the marginal Bekker numbers matter.

## 5. Speech: a voice Aristotle

```
microphone ─► ASR (speech → text) ─► AristotleX ─► TTS (text → speech) ─► speaker
```

- **ASR:** Whisper-style models (trained on very large amounts of weakly supervised audio) are robust and multilingual, and run locally on a Mac.
- **TTS:** modern neural TTS can give Aristotle a consistent voice.
- **Latency is everything in voice:** stream ASR, start TTS on the first sentence of the answer, and keep the whole pipeline under about a second to feel conversational.
  Some APIs offer end-to-end speech models that skip the text step.
- Spoken debate also changes the persona: shorter turns, interruptions, no visible citations (read them aloud briefly, and show them in a side panel).

## 6. Video

Lectures and recorded debates: ASR for transcripts, plus timestamps as locators ("lecture 3, 14:20"), indexed like any other source with provenance and licenses.

## In AristotleX (possible extensions)

- OCR or ColPali over scanned Greek editions, so Aristotle can point to the actual page of Bekker's edition.
- A voice debate mode built on the same agent, with an ASR/TTS layer.
- Images in conversation: a user photographs a page of their textbook and asks Aristotle about it.

## Trade-offs

- **OCR → text vs. image retrieval (ColPali):** a text index is cheap, searchable and citable, while image retrieval keeps layout but has bigger indexes and harder citations.
- **Cascade (ASR → LLM → TTS) vs. end-to-end speech models:** modular and debuggable vs. lower latency and more natural, with less control.

## Beyond our scope

- **Image and video generation** (diffusion models): a different family of models and techniques.
- **Audio understanding beyond speech** (music, environmental sound).

## Read

1. Radford et al., 2021, *Learning Transferable Visual Models From Natural Language Supervision* (CLIP), arXiv:2103.00020.
2. Liu et al., 2023, *Visual Instruction Tuning* (LLaVA), arXiv:2304.08485.
3. Faysse et al., 2024, *ColPali: Efficient Document Retrieval with Vision Language Models*, arXiv:2407.01449.
4. Radford et al., 2022, *Robust Speech Recognition via Large-Scale Weak Supervision* (Whisper), arXiv:2212.04356.

## Assessment

**Concepts**
1. How is CLIP's training objective related to the text embedding training in Lesson 07?
2. Why are OCR errors especially dangerous for a citation-centric product? How do you measure and contain them?
3. When would ColPali beat an OCR pipeline for AristotleX?
4. Where does the latency go in a voice pipeline, and how does streaming help at each stage?

**Code**: Write `learning/exercises/ex31_cer.py` with `cer(reference, hypothesis)`: the character error rate via Levenshtein distance (dynamic programming), divided by the reference length.
Tests: identical strings → 0; one substitution in 10 characters → 0.1; works on polytonic Greek (normalize Unicode first, Lesson 05).

**Design**: Design a pipeline that ingests a scanned Bekker edition so every chunk carries text, Bekker locator, page image link and OCR confidence. How would you find and fix the worst OCR pages?
