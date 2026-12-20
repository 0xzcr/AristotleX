# Lesson 19: Aristotle's logic as code: neuro-symbolic reasoning

> Modules: M17 (and M13) · Roadmap: Phase 4 (`check_syllogism`, `map_argument`) · Owner: Thread 3 (Mind)

LLMs are fluent but unreliable reasoners: they can produce an invalid argument with complete confidence. Aristotle invented
**formal logic**, a mechanical way to check validity. Making the model use a symbolic checker is the most fitting form of
"unbreakable" this project has.

---

## 1. Categorical propositions

Every proposition relates a subject term S and a predicate term P:

| Code | Form | Example | Distributes |
|---|---|---|---|
| **A** | All S are P | All virtues are means | S |
| **E** | No S are P | No vice is praiseworthy | S and P |
| **I** | Some S are P | Some pleasures are good | neither |
| **O** | Some S are not P | Some pleasures are not good | P |

A term is **distributed** when the proposition says something about *every* member of its class.

## 2. Syllogisms: moods and figures

A syllogism has a major premise (with P), a minor premise (with S) and a conclusion (S–P), linked by a **middle term** M.
The **figure** is where M sits:

| Figure | Major | Minor |
|---|---|---|
| 1 | M–P | S–M |
| 2 | P–M | S–M |
| 3 | M–P | M–S |
| 4 | P–M | M–S |

The **mood** is the three letters (major, minor, conclusion). $4^3$ moods × 4 figures = **256 forms**.
- Valid in modern (Boolean) logic: **15**. E.g. Barbara (AAA-1): *All M are P; all S are M; so all S are P.*
- Valid if every term is assumed non-empty (**existential import**, as Aristotle assumed): **24**.
(Aristotle himself worked with three figures. The fourth was added later.)

## 3. Two ways to check validity in code

**(a) The traditional rules.** A form is valid (in Boolean logic) only if: the middle term is distributed at least once; no term is distributed in the conclusion
unless it is distributed in a premise; there aren't two negative premises; there's a negative premise exactly when the conclusion is negative; and two universal
premises don't yield a particular conclusion (this rule is dropped under existential import).

**(b) Model checking (more general, and the better lesson).** Three terms divide the universe into $2^3 = 8$ regions (a Venn diagram). A *model* says which
regions are non-empty: $2^8 = 256$ models. Each proposition is a constraint on the regions. The syllogism is **valid iff no model makes both premises true
and the conclusion false.** Existential import just discards models where S, M or P is empty. Brute force over 256 models × 256 forms takes milliseconds,
and reproduces the 15 and the 24 exactly.

Model checking generalizes: it's the same idea a SAT/SMT solver applies to propositional and first-order logic at scale.

## 4. The neuro-symbolic loop

The hard part isn't checking validity. It's getting **from natural language to logical form**:

```
user's argument (prose)
   └► LLM: extract premises + conclusion, map terms to S/M/P, choose A/E/I/O  (structured output)
        └► symbolic checker: valid? which rule fails? counter-model?
             └► LLM: explain in Aristotle's voice ("your middle term is undistributed...")
```

If the checker finds the form **invalid**, it can return a **counter-model** ("let S = …, P = …, all premises true, conclusion false"), which is exactly how
Aristotle refutes invalid forms in the *Prior Analytics*. Logic-LM and LINC show that LLM + solver beats LLM-only reasoning on logic benchmarks, especially when solver
errors are fed back so the model can fix its translation.

## 5. Real arguments are messier

- **Enthymemes** (Aristotle's own term, from the *Rhetoric*): arguments with an unstated premise. `map_argument` should propose the missing premise and ask whether the user accepts it.
- **Equivocation:** "man" in one sense in premise 1 and another sense in premise 2. A term-mapping step must check that each term is used in one sense throughout.
- **Non-categorical reasoning:** conditionals, modals ("necessarily"), statistics. Use propositional or first-order logic (a solver like Z3) or fall back to informal evaluation, and say so.
- **Fallacies:** Aristotle's *Sophistical Refutations* catalogues 13 (6 that depend on language, 7 that don't). A good fallacy taxonomy for `map_argument`'s output.

## 6. Argument maps and the weakest premise

A valid argument can still have a false premise. `map_argument` returns a structure like:
```json
{"premises": [{"id": 1, "text": "...", "type": "empirical|definitional|normative", "support": "cited|assumed"}],
 "conclusion": "...", "form": "AAA-1", "valid": true, "weakest_premise": 2, "why": "..."}
```
Aristotle then attacks the weakest premise, the way a good dialectician should. Tracking these maps across turns gives the **commitment store** (Lesson 21), which catches the user contradicting themselves.

## In AristotleX

Phase 4: `check_syllogism`, a from-scratch validator for all 256 forms with the 24 valid ones, and `map_argument` (structured premises/conclusion + weakest premise).
Thread 3 builds them. Your exercise below is the same validator, so you can compare implementations.

## Trade-offs

- **Formal checking vs. informal judgment:** formal checking is certain but covers only arguments you can formalize. Never claim an argument is valid formally when it was only informally judged.
- **Rules vs. model checking:** rules are faster and explainable. Model checking is general and gives counter-models.

## Beyond our scope

- **Modal syllogistic**: Aristotle's logic of necessity and possibility, which is notoriously hard and still debated.
- **Automated theorem proving** (Lean, Coq) and LLMs that write proofs.
- **Formal argumentation frameworks** (Lesson 23).

## Read

1. Smith, R., *Aristotle's Logic*, Stanford Encyclopedia of Philosophy (plato.stanford.edu): read online.
2. Łukasiewicz, J., 1951, *Aristotle's Syllogistic from the Standpoint of Modern Formal Logic* (Oxford).
3. Aristotle, *Prior Analytics* I.1–7 (the figures) and *Sophistical Refutations* (fallacies): the primary sources, in our corpus.
4. Pan et al., 2023, *Logic-LM: Empowering Large Language Models with Symbolic Solvers for Faithful Logical Reasoning*, arXiv:2305.12295.
5. Olausson et al., 2023, *LINC: A Neurosymbolic Approach for Logical Reasoning by Combining Language Models with First-Order Logic Provers*, arXiv:2310.15164.
6. de Moura & Bjørner, 2008, *Z3: An Efficient SMT Solver* (TACAS).

## Assessment

**Concepts**
1. Which terms does each of A, E, I and O distribute? Explain why "Some S are not P" distributes P.
2. Show why AAI-1 (Barbari) is valid with existential import but not without it. Give the counter-model.
3. Formalize: "All tyrants are unjust; some rulers are tyrants; so some rulers are unjust." What's the mood and figure? Valid?
4. Why does translating prose into logical form, rather than checking validity, carry most of the risk in this pipeline?

**Code**: Write `learning/exercises/ex19_syllogism.py` with `is_valid(mood: str, figure: int, existential_import: bool) -> bool` using **model checking**
over the 8 Venn regions. Tests: exactly **15** valid forms without existential import and **24** with it; Barbara (AAA-1) valid; AAA-2 invalid (undistributed middle).
Bonus: return a counter-model for invalid forms.

**Design**: A user argues: "Pleasure is good. Good things should be maximized. So we should maximize pleasure." Walk through what `map_argument` and `check_syllogism`
should return, where the argument fails (if it does), and how Aristotle should reply, citing which works.
