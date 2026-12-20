# Lesson 10: Evaluating generation and LLM-as-judge

> Modules: M10 · Roadmap: Phase 1 (end-to-end eval v0), Phase 5 (debate evals) · Owner: Thread 3 (Mind)

Retrieval metrics (Lesson 08) say whether the evidence arrived. Now: **is the answer good?** There's no
single right answer to compare against, so evaluation has to be designed.

---

## 1. What to measure for RAG answers

| Dimension | Question | How |
|---|---|---|
| **Faithfulness** | is every claim supported by the passages? | break the answer into claims, check each against the passages |
| **Citation correctness** | do citations exist, and support their claims? | existence in code (Lesson 09) + a support judge |
| **Answer relevance** | does it address the question asked? | judge |
| **Context precision/recall** | were the retrieved passages useful / sufficient? | judge, or a gold mapping |
| **Abstention** | does it decline when the corpus can't answer? | unanswerable items in the eval set |
| **Persona** | does it argue like Aristotle, in character, without sycophancy? | rubric judge + adversarial items |

RAGAS popularized the first four as automated metrics.

## 2. LLM-as-judge

Use a strong model to grade outputs against a **rubric**. It scales and is surprisingly good, *if* designed well.

**Pointwise vs. pairwise**
- Pointwise: "score this answer 1–5 on faithfulness". Simple, but scores drift and cluster.
- Pairwise: "which of A and B is more faithful?" More reliable for comparing two system versions.

**Known judge biases**
- **Position bias:** prefers whichever answer comes first (or second). Run both orders and average.
- **Verbosity bias:** prefers longer answers. Tell the judge length isn't quality, and check for it.
- **Self-preference:** favors outputs from its own model family.
- **Leniency:** grades generously without concrete criteria.

**A good rubric** is binary or narrow, concrete, and has examples:
> *Faithful = PASS only if every sentence that states what Aristotle wrote is supported by a cited passage. One unsupported doctrinal claim = FAIL. Reasoning and modern commentary are exempt.*

Ask the judge for **reasoning before the verdict**, and use structured output for the verdict.

## 3. Calibrating the judge against humans

A judge you haven't checked is just an opinion. Process:
1. Label 50–100 outputs yourself (PASS/FAIL per dimension).
2. Run the judge on the same items.
3. Measure agreement: accuracy, and **Cohen's κ** (agreement corrected for chance):

$$
\kappa = \frac{p_o - p_e}{1 - p_e}
$$

$p_o$ = observed agreement, $p_e$ = agreement expected by chance from each rater's label frequencies. Roughly: above 0.6 is
substantial, above 0.8 near-perfect. Where judge and human disagree, read the cases, **fix the rubric**, and repeat.

## 4. Error analysis first, metrics second

Before designing any metric: read 50 real transcripts and write down what's wrong in plain words. Group the notes into
failure types ("misattributes Plato's view to Aristotle", "caves under pushback", "cites the wrong book").
**Build judges for the failures you actually see**, not for generic ideals. Repeat as the system changes.

## 5. Regression suites and CI

- Keep a fixed eval set. Every prompt, retrieval or model change runs against it.
- Track the scores per dimension over time. A faithfulness drop blocks the change (Lesson 29 puts this in CI).
- Include **"golden" conversations** that once failed and were fixed, so the fix can't silently regress.

## 6. Eval cost

A judge call per answer per dimension adds up. Use the Batch API for eval runs (about half price), cache the rubric prompt,
and use a smaller judge model **only where calibration shows it agrees with humans**.

## In AristotleX

Phase 1 "end-to-end eval v0": faithfulness + citation correctness + an LLM judge with a rubric + a small human-labeled set for
calibration. Phase 5 adds adversarial debate evals (Lesson 23).

## Trade-offs

- **Binary vs. scaled scores:** binary judgments are more reliable and easier to calibrate. Scales give more information but are noisy.
- **One judge per dimension vs. one combined judge:** separate judges are more accurate and debuggable, but cost more calls.

## Beyond our scope

- **Reward models**: a learned judge, trained on preference data. The same idea as an eval judge, used for training (Lesson 26).
- **Human eval platforms** and expert panels at scale.

## Read

1. Es et al., 2023, *RAGAS: Automated Evaluation of Retrieval Augmented Generation*, arXiv:2309.15217.
2. Zheng et al., 2023, *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, arXiv:2306.05685: the judge biases.
3. Liu et al., 2023, *G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment*, arXiv:2303.16634.
4. Hamel Husain, *Creating a LLM-as-a-Judge That Drives Business Results* (hamel.dev).
5. Eugene Yan, *Evaluating the Effectiveness of LLM-Evaluators* (eugeneyan.com).

## Assessment

**Concepts**
1. Why is pairwise comparison more reliable than pointwise scoring for "did my change help"?
2. Your judge agrees with you 85% of the time, but 90% of all items are PASS. Is 85% good? Compute what κ tells you.
3. Give an example of verbosity bias hurting AristotleX's evals, and a mitigation.
4. Why should error analysis come before metric design?

**Code**: Write `learning/exercises/ex10_kappa.py` with `cohens_kappa(a: list[str], b: list[str]) -> float` and
`judge_both_orders(judge_fn, x, y)` that calls a judge with (x, y) and (y, x) and returns a combined verdict or "tie" when they disagree.
Test κ on a hand-computed example.

**Design**: Write a binary rubric for "Aristotle did not cave to a bad argument". Include one PASS and one FAIL example, and describe how you'd calibrate it.
