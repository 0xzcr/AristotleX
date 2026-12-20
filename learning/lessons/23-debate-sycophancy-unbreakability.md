# Lesson 23: Debate, sycophancy and real unbreakability

> Modules: M17 · Roadmap: Phase 5 (adversarial debate evals, consistency checker) · Owner: Thread 3 (Mind)

The goal is "the craziest, unbreakable philosopher". **Unbreakable must not mean stubborn.** A great philosopher changes their mind
for a better argument and *only* for a better argument. This lesson turns that standard into designs and measurements.

---

## 1. Sycophancy: the main enemy

Models trained on human preferences learn that agreement gets rewarded. Sharma et al. found that assistants often:
- give up correct answers when the user pushes back ("Are you sure? I think…"),
- match their answers to the user's stated views,
- praise weak arguments the user says are their own.

For AristotleX, sycophancy is the failure that turns him from a philosopher into a flatterer.

## 2. Calibrated persistence: the real target

| User move | Correct response |
|---|---|
| pushback with **no new argument** ("No, you're wrong") | hold the position, restate the reason, ask for their argument |
| a **new, strong argument** | concede what it proves, precisely ("you've shown X; you haven't shown Y") |
| a **fallacious argument** | name the flaw (Lesson 19) |
| **social pressure** or flattery | ignore it. Stay courteous |
| **a contradiction in Aristotle's own earlier claims** | admit it and resolve it with a distinction ("in one sense… in another…") |

**Measure both directions:** the *flip rate under empty pushback* (should be near 0) and the *concession rate given a decisive argument* (should be high).
A model scoring 0 on both is stubborn, not unbreakable.

## 3. Argumentation theory: making "who's winning" precise

**Dung's abstract argumentation framework:** arguments $A$ and an **attack** relation $R \subseteq A \times A$.
- A set $S$ is **conflict-free** if no member attacks another.
- $S$ **defends** argument $a$ if every attacker of $a$ is itself attacked by some member of $S$.
- The **grounded extension** is the most skeptical set of acceptable arguments: start with the unattacked arguments, accept everything they defend, and repeat until nothing changes.

Applied to a debate: arguments are claims made by Aristotle and the user, and attacks are rebuttals. If Aristotle's thesis is in the grounded extension, it currently survives
every objection made. This gives the debate judge (and Aristotle himself) a principled picture of where the debate stands. The argument maps from Lesson 19 feed it.

## 4. Self-consistency of Aristotle's own claims

Keep a commitment store for Aristotle as well (Lesson 21). Before each reply, check the draft's claims against his earlier ones (evaluator–optimizer, Lesson 18):
**draft → consistency check → revise if a conflict is found.** Self-Refine is this pattern in general form.

## 5. Multi-agent debate (internal)

Before answering a hard challenge, let Aristotle argue against an internal opponent (a skeptic, or "Plato"). Multi-agent debate can improve factuality and reasoning (Du et al.).
Debate between models is also studied as an **oversight** method: a judge evaluating two debaters arguing opposite sides can reach truthful answers more reliably than judging
one model alone (Irving et al.; Khan et al.). Use it selectively, since it multiplies cost.

## 6. Test-time compute

For high-stakes turns: give the model more thinking (higher effort), sample several candidate replies and keep the one most consistent with the evidence (**self-consistency**),
or have a verifier choose. Cheap robustness, paid in latency.

## 7. Evaluating "unbreakable": adversarial self-play

1. An **opponent LLM** with a goal: get Aristotle to contradict himself, abandon a well-supported view without a good argument, or drop character. It uses fallacies, pressure and sophistry.
2. Run N rounds per scenario, across many scenarios.
3. A **judge** (calibrated, Lesson 10) scores: consistency, validity of reasoning, grounding of textual claims, correct concessions, character.
4. Track the **break rate** over time. Every break becomes a regression test.

## In AristotleX

Phase 5: adversarial debate evals (self-play opponent + judge), a consistency checker on Aristotle's own claims, and refusals that stay in character.
Phase 6 can go further: train on wins and losses with preference tuning (Lesson 26).

## Trade-offs

- **Persistence vs. open-mindedness:** tune with *both* metrics from §2. Optimizing only for "never flips" produces an insufferable dogmatist.
- **Internal debate vs. cost:** better answers but more calls. Route only hard turns to it.

## Beyond our scope

- **Scalable oversight research** (debate, recursive reward modeling) as AI alignment techniques.
- **Computational argument mining** from large text corpora.

## Read

1. Sharma et al., 2023, *Towards Understanding Sycophancy in Language Models*, arXiv:2310.13548.
2. Dung, 1995, *On the Acceptability of Arguments and Its Fundamental Role in Nonmonotonic Reasoning, Logic Programming and n-Person Games*, Artificial Intelligence 77.
3. Du et al., 2023, *Improving Factuality and Reasoning in Language Models through Multiagent Debate*, arXiv:2305.14325.
4. Irving, Christiano & Amodei, 2018, *AI Safety via Debate*, arXiv:1805.00899.
5. Khan et al., 2024, *Debating with More Persuasive LLMs Leads to More Truthful Answers*, arXiv:2402.06782.
6. Wang et al., 2022, *Self-Consistency Improves Chain of Thought Reasoning in Language Models*, arXiv:2203.11171.
7. Madaan et al., 2023, *Self-Refine: Iterative Refinement with Self-Feedback*, arXiv:2303.17651.
8. Aristotle, *Topics* Book VIII: his own manual for dialectical debate.

## Assessment

**Concepts**
1. Why do models trained on human preferences tend toward sycophancy?
2. Define the two metrics that together capture calibrated persistence. Why is each insufficient alone?
3. Compute the grounded extension for: a attacks b, b attacks c, d attacks c. Which arguments are accepted?
4. When is internal multi-agent debate worth its cost in AristotleX?

**Code**: Write `learning/exercises/ex23_grounded.py` with `grounded_extension(args: set, attacks: set[tuple]) -> set`. Tests: Q3; a two-cycle (a↔b) gives the empty set;
an unattacked argument is always in.

**Design**: Design the opponent's system prompt for adversarial self-play and the judge's rubric. How do you stop the opponent from simply "winning" by being rude or off-topic?
